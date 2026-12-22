"""Rebuild cleaned tables, QA report, embedded dashboard and preview from source."""
from pathlib import Path
import hashlib,json, pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/PRSA_data_2010.1.1-2014.12.31.csv'
OUT=ROOT/'data/clean'
OUT.mkdir(parents=True,exist_ok=True)
raw=pd.read_csv(RAW,na_values=['NA'])
required=['No','year','month','day','hour','pm2.5','DEWP','TEMP','PRES','cbwd','Iws','Is','Ir']
assert raw.columns.tolist()==required
d=raw.copy()
for c in required:
    if c!='cbwd': d[c]=pd.to_numeric(d[c],errors='raise')
d['timestamp']=pd.to_datetime(d[['year','month','day','hour']],errors='raise')
d['cbwd']=d.cbwd.str.strip().replace({'cv':'CV'})
assert set(d.cbwd)=={'NE','NW','SE','CV'}
assert d.No.is_unique and not d.timestamp.duplicated().any()
assert d.timestamp.sort_values().reset_index(drop=True).equals(pd.Series(pd.date_range('2010-01-01','2014-12-31 23:00',freq='h')))
assert not (d['pm2.5']<0).any()
assert (d[['Iws','Is','Ir']]>=0).all().all()
assert not (d.PRES<=0).any()
p=d['pm2.5']; q1,q3=p.quantile([.25,.75]); upper=q3+1.5*(q3-q1); p90=float(p.quantile(.9))
assert p90==221
d['Date']=d.timestamp.dt.strftime('%Y-%m-%d')
d['DateKey']=d.timestamp.dt.strftime('%Y%m%d').astype(int)
d['HasReading']=p.notna().astype(int)
d['HighObserved']=((p>=p90)&p.notna()).astype('Int64').mask(p.isna())
d['HighIQRFlag']=(p>upper).astype('Int64').mask(p.isna())
d['DewAboveTempFlag']=(d.DEWP>d.TEMP).astype(int)
rename={'No':'SourceRowID','timestamp':'Timestamp','hour':'Hour','cbwd':'WindCode','pm2.5':'PM25','DEWP':'DewPointC','TEMP':'TemperatureC','PRES':'PressurehPa','Iws':'CumulativeWindSpeed','Is':'CumulativeSnowHours','Ir':'CumulativeRainHours'}
fact=d.rename(columns=rename)[['SourceRowID','Timestamp','DateKey','Hour','WindCode','PM25','DewPointC','TemperatureC','PressurehPa','CumulativeWindSpeed','CumulativeSnowHours','CumulativeRainHours','HasReading','HighObserved','HighIQRFlag','DewAboveTempFlag']]
fact.to_csv(OUT/'FactHourly.csv',index=False)
dates=pd.DataFrame({'Date':pd.date_range('2010-01-01','2014-12-31',freq='D')})
dates['DateKey']=dates.Date.dt.strftime('%Y%m%d').astype(int)
dates['Year']=dates.Date.dt.year;dates['Month']=dates.Date.dt.month
dates['MonthName']=dates.Date.dt.strftime('%b');dates['YearMonth']=dates.Date.dt.strftime('%Y-%m')
dates['Season']=dates.Month.map({12:'Winter',1:'Winter',2:'Winter',3:'Spring',4:'Spring',5:'Spring',6:'Summer',7:'Summer',8:'Summer',9:'Autumn',10:'Autumn',11:'Autumn'})
dates.to_csv(OUT/'DimDate.csv',index=False)
wind=pd.DataFrame({'WindCode':['NE','NW','SE','CV'],'WindLabel':['NE','NW','SE','CV (source cv)']})
wind.to_csv(OUT/'DimWind.csv',index=False)
assert fact.DateKey.isin(dates.DateKey).all() and fact.WindCode.isin(wind.WindCode).all()
assert len(fact)==len(raw) and fact.PM25.isna().sum()==raw['pm2.5'].isna().sum()
assert int(fact.HasReading.sum())==int(p.count())
assert fact.HighObserved.sum()==(p>=p90).sum()
audit={'source_sha256':hashlib.sha256(RAW.read_bytes()).hexdigest(),'raw_rows':len(raw),'clean_rows':len(fact),'raw_columns':len(raw.columns),'clean_fact_columns':len(fact.columns),'raw_missing_by_column':raw.isna().sum().to_dict(),'clean_missing_by_column':fact.isna().sum().to_dict(),'raw_exact_duplicate_rows':int(raw.duplicated().sum()),'raw_duplicate_hour_keys':int(raw.duplicated(['year','month','day','hour']).sum()),'clean_duplicate_timestamps':int(fact.Timestamp.duplicated().sum()),'missing_expected_hour_slots':0,'invalid_pm25_negatives':int((p<0).sum()),'zero_pm25_observations_retained':int((p==0).sum()),'wind_categories_before':raw.cbwd.value_counts().to_dict(),'wind_categories_after':fact.WindCode.value_counts().to_dict(),'dew_above_temp_flag_count':int(fact.DewAboveTempFlag.sum()),'iqr_upper_fence':float(upper),'above_iqr_fence_retained':int(fact.HighIQRFlag.sum()),'observed_hours':int(p.count()),'coverage_pct':float(p.count()/len(p)*100),'mean_pm25':float(p.mean()),'median_pm25':float(p.median()),'p90_pm25':p90,'high_readings':int(fact.HighObserved.sum()),'high_reading_pct':float(fact.HighObserved.sum()/p.count()*100),'min_pm25':float(p.min()),'max_pm25':float(p.max()),'date_dimension_rows':len(dates),'wind_dimension_rows':len(wind)}
(ROOT/'docs/quality_report.json').write_text(json.dumps(audit,indent=2)+'\n')
print(json.dumps(audit,indent=2))
# Compact row-level payload retains each hourly slot, including null readings.
rows=[[int(y),int(m),int(h),w,None if pd.isna(v) else int(v)] for y,m,h,w,v in zip(d.year,d.month,d.hour,d.cbwd,p)]
template=(ROOT/'src/dashboard.template.html').read_text()
(ROOT/'index.html').write_text(template.replace('@@DATA@@',json.dumps(rows,separators=(',',':'))))
raw.describe(include='all').T.to_csv(ROOT/'docs/raw_profile.csv')
fact.describe(include='all').T.to_csv(ROOT/'docs/clean_profile.csv')
