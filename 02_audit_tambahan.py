import pandas as pd, glob
import sys; D=sys.argv[1].rstrip('/')+'/'
L=lambda n: pd.read_csv(glob.glob(D+'*'+n)[0],dtype=str)
c,o,oi,p,r=L('customers_dataset.csv'),L('orders_dataset.csv'),L('order_items_dataset.csv'),L('order_payments_dataset.csv'),L('order_reviews_dataset.csv')
g=c.groupby('customer_unique_id')
for col in ['customer_zip_code_prefix','customer_city','customer_state']:
    m=g[col].nunique(); print('unique_id with >1 distinct',col,':',(m>1).sum())
print('order w/o payment:', o[~o.order_id.isin(p.order_id)][['order_id','order_status']].values.tolist())
print('not_defined payments:', p[p.payment_type=='not_defined'][['order_id','payment_value']].values.tolist())
print('orders w/o items by status:', o[~o.order_id.isin(oi.order_id)].order_status.value_counts().to_dict())
d=r[r.review_id.duplicated(keep=False)].sort_values('review_id'); print(d.head(4).to_string())
print('orders with >1 review by status of review_id dup:', r.groupby('order_id').size().gt(1).sum())
j=pd.concat([oi.assign(v=oi.price.astype(float)+oi.freight_value.astype(float)).groupby('order_id').v.sum(),p.assign(v=p.payment_value.astype(float)).groupby('order_id').v.sum()],axis=1,keys=['i','p']).dropna()
d=(j.i-j.p); print('mismatch: payments>items',(d<-0.01).sum(),' items>payments',(d>0.01).sum(), 'max abs',d.abs().max())
print('seller zip->state viol example'); s=L('sellers_dataset.csv'); x=s.groupby('seller_zip_code_prefix').seller_state.nunique(); print(s[s.seller_zip_code_prefix.isin(x[x>1].index[:2])].sort_values('seller_zip_code_prefix').to_string())
print('city spelling sample:', sorted(set(s.seller_city[s.seller_city.str.contains('paulo|janeiro',case=False)]))[:12])
