import os
import pandas as pd
import sqlite3

def extract_tables(plumber_page, page_num, conn, out_dir):

    tables = plumber_page.extract_tables()
    table_records = []
    
    for t_index, table_data in enumerate(tables):
        if not table_data or len(table_data) < 1:
            print(f"Skipping empty table {t_index} on page {page_num}.")
            continue

    
        headers = table_data[0]
     
        cleaned_headers = []
        header_counts = {}
        for i, header in enumerate(headers):
         
            if header is None or str(header).strip() == "":
                header = f"Column_{i}" 
            

            header = str(header).strip().replace('\n', ' ').replace('\r', '')
            header = ''.join(c for c in header if c.isalnum() or c.isspace() or c == '_').strip()
            header = '_'.join(header.split()).lower() 
            
            # Handle duplicate headers
            if header in header_counts:
                header_counts[header] += 1
                header = f"{header}_{header_counts[header]}"
            else:
                header_counts[header] = 1
            
            cleaned_headers.append(header)

        if not cleaned_headers or all(h == "" for h in cleaned_headers):
            print(f"Error processing table {t_index} on page {page_num}: No valid column names after cleaning.")
            continue

        if len(cleaned_headers) != len(set(cleaned_headers)):
            # This is a fallback if the above logic didn't catch all duplicates
            temp_headers = []
            final_headers = {}
            for header in cleaned_headers:
                if header in final_headers:
                    final_headers[header] += 1
                    temp_headers.append(f"{header}_{final_headers[header]}")
                else:
                    final_headers[header] = 1
                    temp_headers.append(header)
            cleaned_headers = temp_headers


        # Prepare data rows
        data_rows = table_data[1:]

        try:
            # Create a temporary DataFrame from the extracted table data
            # Use the cleaned headers for the DataFrame
            df = pd.DataFrame(data_rows, columns=cleaned_headers)
            df.columns = df.columns.astype(str)


            sql_table_name = f'page_{page_num}_table_{t_index}'
            
            df.to_sql(sql_table_name, conn, if_exists='replace', index=False)
            
            # Insert metadata into the master table
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO pdf_tables (page_num, table_index, rows_count, cols_count)
                VALUES (?, ?, ?, ?);
            ''', (page_num, t_index, len(data_rows), len(cleaned_headers)))
            conn.commit()

            #print(f"Stored table {t_index} from page {page_num} into table '{sql_table_name}' with {len(data_rows)} rows and {len(cleaned_headers)} columns.")

            table_records.append({
                "page": page_num,
                "type": "Table",
                "sql_table_name": sql_table_name,
                "rows_count": len(data_rows),
                "cols_count": len(cleaned_headers)
            })
        except Exception as e:
            print(f"Error processing table {t_index} on page {page_num}: {e}")
                
    return table_records
