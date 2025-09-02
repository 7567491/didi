import pandas as pd

df = pd.read_csv('acc9342.csv')

shenzhen_customers = df[df['Primary State/Province'] == 'Shenzhen']

top_30_shenzhen_customers = shenzhen_customers.head(30)

output_df = pd.DataFrame({
    '客户名称': top_30_shenzhen_customers['Account Name'],
    '地址': top_30_shenzhen_customers['Primary  Street']
})

output_df.to_csv('acc30.csv', index=False, encoding='utf-8-sig')

print("已成功提取30个深圳最大客户信息到 acc30.csv")