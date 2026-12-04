import pandas as pd, glob, re
import sys; D=sys.argv[1].rstrip('/')+'/'
L=lambda n: pd.read_csv(glob.glob(D+'*'+n)[0],dtype=str,encoding='utf-8-sig')
c,o,oi,p,r,pr,s,tr=[L(n) for n in ['customers_dataset.csv','orders_dataset.csv','order_items_dataset.csv','order_payments_dataset.csv','order_reviews_dataset.csv','products_dataset.csv','sellers_dataset.csv','category_name_translation.csv']]
def fd(df,det,dep):
    det=[det] if isinstance(det,str) else det; dep=[dep] if isinstance(dep,str) else dep
    g=df.groupby(det,dropna=False)[dep].nunique(dropna=False).max(axis=1); return int((g>1).sum()), len(g)
print('== FD tests: (violating determinant values, distinct determinant values)')
print('customers customer_id -> all', [fd(c,'customer_id',x) for x in ['customer_unique_id','customer_zip_code_prefix','customer_city','customer_state']])
print('customers zip->state', fd(c,'customer_zip_code_prefix','customer_state'))
print('customers zip->city', fd(c,'customer_zip_code_prefix','customer_city'))
print('customers city->state', fd(c,'customer_city','customer_state'))
print('customers (zip,city)->state', fd(c,['customer_zip_code_prefix','customer_city'],'customer_state'))
print('customers unique_id->zip', fd(c,'customer_unique_id','customer_zip_code_prefix'))
print('sellers zip->state', fd(s,'seller_zip_code_prefix','seller_state'),'zip->city',fd(s,'seller_zip_code_prefix','seller_city'),'city->state',fd(s,'seller_city','seller_state'))
# zip overlap customers vs sellers and state conflict
cz=c.drop_duplicates('customer_zip_code_prefix').set_index('customer_zip_code_prefix').customer_state
sz=s.drop_duplicates(['seller_zip_code_prefix','seller_state'])
j=sz.merge(cz.rename('cs'),left_on='seller_zip_code_prefix',right_index=True)
print('seller zips also in customers:',s.seller_zip_code_prefix.isin(cz.index).sum(),'of',len(s),'| seller states conflicting with customer state for same zip (rows):',(j.seller_state!=j.cs).sum())
print('== order_items partial deps')
print('order_id->shipping_limit_date',fd(oi,'order_id','shipping_limit_date'),'| order_id->price',fd(oi,'order_id','price'),'| order_id->freight',fd(oi,'order_id','freight_value'),'| order_id->product_id',fd(oi,'order_id','product_id'),'| order_id->seller_id',fd(oi,'order_id','seller_id'))
print('(order_id,seller_id)->shipping_limit_date',fd(oi,['order_id','seller_id'],'shipping_limit_date'))
print('product_id->price',fd(oi,'product_id','price'),'| product_id->seller_id',fd(oi,'product_id','seller_id'),'| seller_id->price',fd(oi,'seller_id','price'))
print('(order_id,product_id,seller_id) -> price',fd(oi,['order_id','product_id','seller_id'],'price'))
print('== payments partial deps')
print('order_id->payment_type',fd(p,'order_id','payment_type'),'| order_id->installments',fd(p,'order_id','payment_installments'),'| order_id->payment_value',fd(p,'order_id','payment_value'))
print('== reviews')
for dep in ['review_score','review_comment_title','review_comment_message','review_creation_date','review_answer_timestamp']:
    print('review_id->',dep,fd(r,'review_id',dep),end=' | ')
print('\norder_id->review_id',fd(r,'order_id','review_id'),'| order_id->review_score',fd(r,'order_id','review_score'))
print('distinct review_id',r.review_id.nunique(),'rows',len(r),'| review_id in >1 order:',int((r.groupby('review_id').order_id.nunique()>1).sum()),'max orders per review_id',r.groupby('review_id').order_id.nunique().max())
print('orders with >1 distinct review_id:',int((r.groupby('order_id').review_id.nunique()>1).sum()),'max',r.groupby('order_id').review_id.nunique().max())
print('rows with nonempty message that are duplicates of review_id:',int((r.duplicated('review_id')&r.review_comment_message.notna()).sum()))
print('== products')
print('category->weight/dims',[fd(pr,'product_category_name',x) for x in ['product_weight_g','product_length_cm']],'| category->name_len',fd(pr,'product_category_name','product_name_lenght'))
print('translation english unique:',tr.product_category_name_english.is_unique)
print('== 1NF atomicity (non-atomic city cells)')
pat=r'[/,\\]|\d'
print('customers city with / , \\ or digit:',c.customer_city.str.contains(pat).sum(),'| distinct',c.customer_city[c.customer_city.str.contains(pat)].nunique())
print('sellers city with / , \\ or digit:',s.seller_city.str.contains(pat).sum(),'| examples',s.seller_city[s.seller_city.str.contains(pat)].tolist()[:8])
print('sellers city with double/trailing space:',s.seller_city.str.contains(r'  |^\s|\s$').sum())
print('review_comment_message with embedded newline:',r.review_comment_message.fillna('').str.contains('\n|\r').sum())
print('== zip_codes extraction sizes')
print('customers rows',len(c),'distinct zip',c.customer_zip_code_prefix.nunique(),'| orders state values redundant:',len(c)-c.customer_zip_code_prefix.nunique())
print('reviews text cells redundant (dup review_id rows):',len(r)-r.review_id.nunique())
print('zip->state in customers distinct pairs:',c[['customer_zip_code_prefix','customer_state']].drop_duplicates().shape[0])
