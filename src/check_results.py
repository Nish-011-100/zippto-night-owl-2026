"""Regression checks against the independently computed v1.1 answers."""
import pandas as pd
import numpy as np
from pathlib import Path
base=Path('data/processed')
def result(i):return pd.read_csv(base/f'q{i}.csv')
for i,value in [(1,316981),(3,16.890391),(8,85.715879),(10,3702),(11,102224)]:
    np.testing.assert_allclose(result(i).iat[0,0],value,atol=1e-6)
cities=result(2)
assert cities.city.tolist()==['Bengaluru','Mumbai','Gurugram','Hyderabad']
np.testing.assert_allclose(cities.net,[32123771.74,29164027.49,17017372.66,16815852.52],rtol=0,atol=.001)
for i,pair in [(4,[575.300771,475.075972]),(5,[66.584016,80.312170]),(6,[97.174278,-21.521775]),(9,[1.810398,2.718752])]:
    np.testing.assert_allclose(result(i).sort_values('band').iloc[:,1],pair,atol=1e-6)
assert result(7).city.item()=='Hyderabad'
np.testing.assert_allclose(result(7).margin.item(),-52.143089)
np.testing.assert_allclose(result(12).sort_values('arm')[['r','lift']],[[.650129,0],[.746706,14.854998]],atol=1e-6)
cube=pd.read_csv('summary.csv')
assert len(cube)==2349 and cube.Orders.min()>=55
for name,original in [('summary.csv','baseline.csv'),('effects.csv','original.csv')]:
    if (base/original).exists():
        pd.testing.assert_frame_equal(pd.read_csv(name),pd.read_csv(base/original),atol=1e-6,rtol=1e-8)
        print(name,'matches previous release')
print('12 answers passed')
