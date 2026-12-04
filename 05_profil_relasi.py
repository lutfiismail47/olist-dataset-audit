import pandas as pd, glob
import sys; D=sys.argv[1].rstrip('/')+'/'
L=lambda n: pd.read_csv(glob.glob(D+'*'+n)[0],dtype=str,encoding='utf-8-sig')
c,o,oi,p,r,pr,s,tr=[L(n) for n in ['customers_dataset.csv','orders_dataset.csv','order_items_dataset.csv','order_payments_dataset.csv','order_reviews_dataset.csv','products_dataset.csv','sellers_dataset.csv','category_name_translation.csv']]
print('products never ordered:',(~pr.product_id.isin(oi.product_id)).sum(),'of',len(pr))
print('sellers never in items:',(~s.seller_id.isin(oi.seller_id)).sum(),'of',len(s))
print('translation cats w/o products:',(~tr.product_category_name.isin(pr.product_category_name)).sum())
print('customers (unique) with >=1 order:', c.customer_unique_id.nunique(), '| orders per unique_id max/mean:', c.groupby('customer_unique_id').size().max(), round(c.groupby('customer_unique_id').size().mean(),3))
print('items per product max:',oi.groupby('product_id').size().max(),'| items per seller max:',oi.groupby('seller_id').size().max())
print('sellers per order max:',oi.groupby('order_id').seller_id.nunique().max(),'| orders with >1 seller:',(oi.groupby('order_id').seller_id.nunique()>1).sum())
print('products per order max:',oi.groupby('order_id').product_id.nunique().max())
print('same product repeated in order (qty>1 rows):',(oi.groupby(['order_id','product_id']).size()>1).sum())
print('products per seller max:',oi.groupby('seller_id').product_id.nunique().max(),'| sellers per product max:',oi.groupby('product_id').seller_id.nunique().max(), '| products w/ >1 seller:',(oi.groupby('product_id').seller_id.nunique()>1).sum())
