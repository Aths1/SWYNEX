#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
import numpy as np


# In[2]:


df = pd.read_csv(r"C:/Users/athar/OneDrive/Desktop/SWYNEX/retail-sales-raw.csv")


# In[3]:


df.head()


# In[4]:


df.shape


# In[5]:


df.columns


# In[6]:


df.info()


# Check missing values:

# In[7]:


df.isnull().sum()


# Check duplicate records:

# In[8]:


df.duplicated().sum()


# Check unique order IDs:

# In[9]:


df['order_id'].nunique()


# Inspect duplicate order IDs:

# In[10]:


df[df['order_id'].duplicated(keep=False)] \
    .sort_values('order_id')


# Check category values:

# In[11]:


df['category'].unique()


# # Check returned transactions:

# In[12]:


df['returned'].value_counts()


# inspect the duplicates.

# In[13]:


duplicate_rows = df[df.duplicated(keep=False)]

print("Duplicate rows:", df.duplicated().sum())


# Create a cleaned working copy:

# In[14]:


df_clean = df.drop_duplicates(keep='first').copy()


# Compare the number of rows:

# In[15]:


print("Original rows:", len(df))

print("Rows after removing duplicates:",
      len(df_clean))

print("Removed rows:",
      len(df) - len(df_clean))


# In[16]:


#Date conversion:


# In[17]:


df_clean['date_parsed'] = pd.to_datetime(
    df_clean['date'],
    format='%Y-%m-%d',
    errors='coerce'
)


# In[18]:


#Identify invalid records:


# In[19]:


problem_mask = (
    df_clean['date_parsed'].isna()
    |
    df_clean['unit_price'].isna()
)


# In[20]:


#Count them:


# In[21]:


print("Invalid dates:",
      df_clean['date_parsed'].isna().sum())

print("Missing prices:",
      df_clean['unit_price'].isna().sum())

print("Total problematic records:",
      problem_mask.sum())


# In[22]:


#Find records with missing unit_price:


# In[23]:


missing_prices = df_clean[
    df_clean['unit_price'].isna()
]


# In[24]:


#Count missing prices:


# In[25]:


print("Missing prices:",
      len(missing_prices))

identify records that have either an invalid date or missing price:
# In[26]:


problem_mask = (
    df_clean['date_parsed'].isna()
    |
    df_clean['unit_price'].isna()
)

quarantine = df_clean[problem_mask].copy()


# In[27]:


#Add a reason for quarantine:


# In[28]:


quarantine['reason'] = np.select(
    [
        df_clean.loc[problem_mask, 'date_parsed'].isna()
        & df_clean.loc[problem_mask, 'unit_price'].isna(),

        df_clean.loc[problem_mask, 'date_parsed'].isna()
    ],
    [
        'Invalid date and missing unit_price',
        'Invalid date'
    ],
    default='Missing unit_price'
)


# In[29]:


#Save the quarantine file:


# In[30]:


quarantine.to_csv(
    r"C:\Users\athar\OneDrive\Desktop\SWYNEX\Squarantined_records.csv",
    index=False
)


# In[31]:


#remove these records from your accepted dataset:


# In[32]:


df_clean = df_clean[~problem_mask].copy()


# In[33]:


#Standardize category names


# In[34]:


df_clean['category'] = (
    df_clean['category']
    .str.strip()
    .str.title()
)


# In[35]:


#Check the results:


# In[36]:


df_clean['category'].value_counts()


# In[37]:


#alculate transaction amounts


# In[38]:


df_clean['sales_amount'] = np.where(
    df_clean['returned'] == 0,
    df_clean['quantity'] * df_clean['unit_price'],
    np.nan
)


# In[39]:


#Export your clean dataset


# In[40]:


df_clean = df_clean.drop(
    columns=['date_parsed']
)


# In[41]:


#Save your final dataset:


# In[42]:


df_clean.to_csv(
    r"C:\Users\athar\OneDrive\Desktop\SWYNEX\S\retail-sales-clean.csv",
    index=False
)


# In[43]:


quality_log = pd.DataFrame({
    'check': [
        'Original records',
        'Exact duplicates removed',
        'Records after deduplication',
        'Invalid dates',
        'Missing unit prices',
        'Quarantined records',
        'Accepted records'
    ],

    'result': [
        525,
        25,
        500,
        10,
        8,
        17,
        483
    ]
})

quality_log.to_csv(
    r"C:\Users\athar\OneDrive\Desktop\SWYNEX\S\quality_log.csv",
    index=False
)

