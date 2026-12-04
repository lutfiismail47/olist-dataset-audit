import pandas as pd, glob
import sys; D=sys.argv[1].rstrip('/')+'/'
r=pd.read_csv(glob.glob(D+'*order_reviews*')[0],dtype=str)
d=r[r.review_id.duplicated(keep=False)]
g=d.groupby('review_id')
for col in ['review_score','review_comment_title','review_comment_message','review_creation_date','review_answer_timestamp']:
    print(col,'dup review_ids w/ >1 distinct value:',(g[col].nunique(dropna=False)>1).sum(),'of',g.ngroups)
c=pd.read_csv(glob.glob(D+'*customers_dataset*')[0],dtype=str)
print('customer_id -> unique_id/zip/city/state functional:', all(c.groupby('customer_id')[x].nunique().max()==1 for x in ['customer_unique_id','customer_zip_code_prefix','customer_city','customer_state']))
