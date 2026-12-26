"""Muat turun Overture Maps (ODbL) untuk satu kotak: ambil_peta.py <tema> <jenis> <keluar.parquet> <lon0,lat0,lon1,lat1>"""
import sys,os,time,json,concurrent.futures as cf
import pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc, pyarrow as pa
theme,typ,out=sys.argv[1:4]
B=tuple(map(float,sys.argv[4].split(',')))
kw=dict(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],connect_timeout=20,request_timeout=40)
try: s3=fs.S3FileSystem(tls_ca_file_path='/root/.ccr/ca-bundle.crt',**kw)
except TypeError: s3=fs.S3FileSystem(**kw)
t0=time.time()
base=f'overturemaps-us-west-2/release/2026-12-16.0/theme={theme}/type={typ}'
fl=[f.path for f in s3.get_file_info(fs.FileSelector(base)) if f.path.endswith('.parquet')]
print(typ,'files',len(fl),flush=True)
def scan(p):
    f=pq.ParquetFile(p,filesystem=s3,pre_buffer=True); md=f.metadata; res=[]
    names=[md.row_group(0).column(i).path_in_schema for i in range(md.num_columns)]
    ix={k:names.index('bbox.'+k) for k in('xmin','xmax','ymin','ymax')}
    rgs=[]
    for r in range(md.num_row_groups):
        g=md.row_group(r); s={k:g.column(i).statistics for k,i in ix.items()}
        if s['xmin'].min<=B[2] and s['xmax'].max>=B[0] and s['ymin'].min<=B[3] and s['ymax'].max>=B[1]: rgs.append(r)
    if not rgs: return None
    want=[c for c in('id','geometry','bbox','names','height','num_floors','class','subtype','categories','has_parts','road_surface','subclass','access_restrictions','speed_limits','level_rules','road_flags','rail_flags','prohibited_transitions','connectors','width_rules','level','is_underground','roof_shape','roof_height','facade_color','facade_material','roof_color','min_height','building_id','source_tags','surface','basic_category','addresses','brand') if c in f.schema_arrow.names]
    t=f.read_row_groups(rgs,columns=want); b=t['bbox'].combine_chunks()
    g=lambda k:pc.struct_field(b,k)
    m=pc.and_(pc.and_(pc.less_equal(g('xmin'),B[2]),pc.greater_equal(g('xmax'),B[0])),pc.and_(pc.less_equal(g('ymin'),B[3]),pc.greater_equal(g('ymax'),B[1])))
    return t.filter(m)
with cf.ThreadPoolExecutor(12) as ex: ts=[t for t in ex.map(scan,fl) if t is not None and t.num_rows]
t=pa.concat_tables(ts,promote_options='default'); pq.write_table(t,out)
print(typ,'rows',t.num_rows,round(time.time()-t0),'s')
