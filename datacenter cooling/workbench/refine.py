"""Separate spatial and temporal effects on wall boiling."""
from boiling import case,out,ThreadPoolExecutor,csv
import numpy as np
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:
  tests=[(24,True),(30,False)]
  jobs=[pool.submit(case,('oil',50000,n),half) for n,half in tests]
  runs=[job.result() for job in jobs]
 with open(out/'boiling_refinement.csv','w') as f:
  w=csv.writer(f)
  w.writerow('n,maxCo,max_dt_s,time_s,mean_void,max_void,liquid_max_C,gas_max_C,min_Pa,max_Pa,closure'.split(','))
  for (n,half),rows in zip(tests,runs):
   assert len(rows)==8 and all(np.isfinite(r[3:]).all() for r in rows)
   for r in rows:w.writerow([n,.1 if half else .2,.001 if half else .002,*r[3:]])
