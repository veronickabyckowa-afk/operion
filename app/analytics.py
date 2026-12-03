"""Descriptive metrics and a time-ordered demand forecasting baseline."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from app.db import rows

def overview():
    products=pd.DataFrame(rows('SELECT * FROM products ORDER BY sku'))
    sales=pd.DataFrame(rows('SELECT * FROM sales ORDER BY day'))
    daily=sales.groupby('day',as_index=False).units.sum()
    quality=rows('SELECT COUNT(*) total, COALESCE(SUM(passed),0) passed FROM inspections')[0]
    tickets=rows("SELECT COUNT(*) n FROM tickets WHERE status!='Done'")[0]['n']
    return {'inventory_value':round(float((products.stock*products.price).sum()),2),
        'low_stock':int((products.stock<products.minimum).sum()),'open_tickets':tickets,
        'quality_rate':round(100*quality['passed']/max(quality['total'],1),1),
        'daily':daily.to_dict('records')[-28:]}

def forecast(sku):
    records=rows('SELECT day,units FROM sales WHERE sku=? ORDER BY day',(sku,))
    if len(records)<28:
        raise ValueError('At least 28 daily observations are required')
    y=np.array([r['units'] for r in records],dtype=float)
    def features(t):
        t=np.asarray(t); return np.column_stack([t,np.sin(2*np.pi*t/7),np.cos(2*np.pi*t/7)])
    t=np.arange(len(y)); split=len(y)-14
    # Hold out the most recent 14 days rather than randomly splitting time series.
    model=Ridge(alpha=1).fit(features(t[:split]),y[:split])
    pred=np.maximum(0,model.predict(features(t[split:])))
    mae=float(mean_absolute_error(y[split:],pred)); baseline=float(mean_absolute_error(y[split:],np.tile(y[split-7:split],2)))
    model.fit(features(t),y)
    future=np.maximum(0,model.predict(features(np.arange(len(y),len(y)+7))))
    return {'sku':sku,'history':records[-28:],'forecast':[round(float(v),1) for v in future],
        'mae':round(mae,2),'seasonal_naive_mae':round(baseline,2),'holdout_days':14}
