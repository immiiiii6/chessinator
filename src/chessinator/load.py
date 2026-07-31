#function to load to duckdb

import pandas as pd
import duckdb

# takes as input a list of dictionaries, to convert to a 
# dataframe before storing into duckdb
def load_df_to_duckdb(dictionary_table, table_name, con):
    dataframe = pd.DataFrame(dictionary_table)
    con.execute(f"""
    CREATE OR REPLACE TABLE {table_name} AS
    SELECT * FROM dataframe
    """)