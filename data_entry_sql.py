import sqlite3
import csv

def see_tables(conn, cursor):
	print("==== VIEW THE TABLES ====\n")
	
	cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
	# Extract the table names from the list of tuples
	tables = [row[0] for row in cursor.fetchall()]
	print(tables, end="\n\n")

def create_table(conn, cursor):
	print("==== CREATE NEW TABLE ====\n")
	
	table_name = input("Enter new table name (or 'Q' to cancel): ").strip()
	if table_name.lower() == 'q' or not table_name:
		print()
		return
		
	columns = []	# Stores strings formated: "id datatype/size constraint"
	
	while True:
		# Live visual preview of the table so far
		print(f"\n--- Table Blueprint: {table_name} ---")
		if not columns:
			print("(No columns added yet)")
		else:
			for i, col, in enumerate(columns, 1):
				print(f"{i}. {col}")
		print("-" * 35)
		
		col_name = input("Column name (or 'DONE' to build / 'Q' to cancel): ").strip()
		if col_name.lower() == 'q':
			return
		if col_name.lower() == 'done':
			if not columns:
				print("Error: You need at least one column.")
				continue
			break
			
		# Numbered shortcuts save typing repetitive SQL keywords
		print("Type: [1] INTEGER	[2] TEXT	[3] REAL	[4] Custom")
		type_choice = input("Choose type: ").strip()
		type_map = {"1": "INTEGER", "2": "TEXT", "3": "REAL"}
		col_type = type_map.get(type_choice) or input("Enter custom type (e.g., VARCHAR(40)): ").strip()
		
		print("Constraint: [1] None	[2] PRIMARY KEY	[3] NOT NULL	[4] Custom")
		const_choice = input("Choose constraint: ").strip()
		const_map = {"1": "", "2": "PRIMARY KEY", "3": "NOT NULL"}
		constraint = const_map[const_choice] if const_choice in const_map else input("Enter custom constraint: ").strip()
		
		# Combine cleanly without extra spaces
		col_def = f"{col_name} {col_type} {constraint}".strip()
		columns.append(col_def)
		
	# Build and run one clean SQL statement to build the table
	sql = f"CREATE TABLE {table_name} (\n	" + ",\n	".join(columns) + "\n);"
	try:
		cursor.execute(sql)
		conn.commit()
		print(f"\nSuccess! Created table:\n{sql}\n")
	except sqlite3.OperationalError as e:
		print(f"\nSQL Error: {e}\n")
		
def drop_table(conn, cursor):
	print("==== DELETE TABLE ====\n")
	
	table_name = input("Enter name of table to drop: ")
	
	# Safety check
	confirm = input(f"WARNING: Delete '{table_name}'? (y/n): ").strip().lower()
	if confirm == 'y':
		try:
			cursor.execute(f"DROP TABLE {table_name};")
			conn.commit()
			print(f"Success! Deleted table: {table_name}\n")
		except sqlite3.OperationalError as e:
			print(f"SQL Error: {e}\n")
	else:
		print("Deletion cancelled\n")
	
def query_table(conn, cursor):
	print("==== QUERY TABLE ====\n")
	
	table_name = input("Enter table name (or 'Q' to cancel): ").strip()
	if table_name.lower() == 'q' or not table_name:
		print()
		return
		
	cursor.execute(f"PRAGMA table_info({table_name});")
	columns_info = cursor.fetchall()
	
	if not columns_info:
		print(f"Error: Table '{table_name}' does not exist\n")
		return
		
	col_names = [col[1] for col in columns_info]
	print(f"Columns: {', '.join(col_names)}\n")
	
	# Quick choice: view everything or filter by column
	mode = input("[1] View all rows	[2] Filter by column: ").strip()
	
	try:
		if mode == "1":
			cursor.execute(f"SELECT * FROM {table_name};")
		elif mode == "2":
			where_col = input("Column to filter by: ").strip()
			if where_col not in col_names:
				print(f"Error: '{where_col}' is not a valid column\n")
				return
			where_val = input(f"Value in '{where_col}' to match: ").strip()
			cursor.execute(f"SELECT * FROM {table_name} WHERE {where_col} = ?;", (where_val,))
		else:
			print(f"Error: Invalid input\n")
			return
			
		rows = cursor.fetchall()
	except sqlite3.Error as e:
		print(f"SQL Error: {e}\n")
		return
		
	if not rows:
		print("\nNo rows found\n")
		return
		
	# Format output into aligned columns
	widths = [max(len(str(col)), max(len(str(r[i])) for r in rows)) for i, col in enumerate(col_names)]
	header = " | ".join(col.ljust(widths[i]) for i, col in enumerate(col_names))
	print("\n" + header)
	print("-" * len(header))
	for row in rows:
		print(" | ".join(str(val).ljust(widths[i]) for i, val in enumerate(row)))
	print()
	
def update_column(conn, cursor):
	print("==== UPDATE COLUMN ====\n")
	
	table_name = input("Enter table name (or 'Q' to cancel): ").strip()
	if table_name.lower() == 'q' or not table_name:
		print()
		return
		
	# Verify table exists and get column names
	cursor.execute(f"PRAGMA table_info({table_name});")
	columns_info = cursor.fetchall()
	
	if not columns_info:
		print(f"Error: Table '{table_name}' does not exist\n")
		return
		
	valid_columns = [col[1] for col in columns_info]
	print(f"Available columns: {', '.join(valid_columns)}\n")
	
	while True:
		# SET: Which column gets a new value?
		target_col = input("Column to update ('Q' to cancel): ").strip()
		
		if target_col.lower() == 'q':
			return
		if target_col not in valid_columns:
			print(f"Error: '{target_col}' is not a valid column\n")
			continue
			
		new_val = input(f"Enter new value for '{target_col}': ").strip()
		
		# WHERE: Which rows should change?
		where_col = input("WHERE column to match (or 'ALL' for every row): ").strip()
		
		if where_col.lower() == 'q':
			return
		if where_col.upper() == "ALL":
			confirm = input(f"Update '{target_col}' to '{new_val}' for ALL rows? (y/n): ").strip().lower()
			if confirm == 'y':
				cursor.execute(f"UPDATE {table_name} SET {target_col} = ?;", (new_val,))
				conn.commit()
				print(f"Success! Updated {cursor.rowcoun} row(s)\n")
				return
			continue
			
		if where_col not in valid_columns:
			print(f"Error: '{where_col}' is not a valid column\n")
			continue
			
		where_val = input(f"Enter value in '{where_col}' to match: ").strip()
		
		# Preview maching rows before changing anything
		cursor.execute(f"SELECT * FROM {table_name} WHERE {where_col} = ?;", (where_val,))
		matches = cursor.fetchall()
		if not matches:
			print(f"No rows found where {where_col} = '{where_val}'. Try again\n")
			continue
			
		print(f"\nFound {len(matches)} matching row(s):")
		for row in matches:
			print(f"{row}")
			
		confirm = input(f"\nSet {target_col} = '{new_val}' for these row(s)? (y/n): ").strip().lower()
		if confirm == 'y':
			try:
				cursor.execute(
					f"UPDATE {table_name} SET {target_col} = ? WHERE {where_col} = ?;",
					(new_val, where_val)
				)
				conn.commit()
				print(f"Success! Updated {cursor.rowcount} row(s)\n")
				return
			except sqlite3.IntegrityError as e:
				print(f"SQL Error: {e}\n")
		else:
			print("Update cancelled\n")	
	
def insert_row(conn, cursor):
	print("==== INSERT A ROW ====\n")
	
	table_name = input("Enter table name (or 'Q' to cancel): ").strip()
	if table_name.lower() == 'q' or not table_name:
		print()
		return
		
	# Fetch column metadata
	cursor.execute(f"PRAGMA table_info({table_name});")
	columns_info = cursor.fetchall()
	
	if not columns_info:
		print(f"Error: Table '{table_name}' does not exist\n")
		return
		
	col_names = []
	values = []
	
	print(f"\n--- Inserting into '{table_name}' ---")
	for col in columns_info:
		name = col[1]
		col_type = col[2]
		is_pk = col[5]
		
		# Skip auto-incrementing integer primary keys if left blank
		pk_tag = " [PRIMARY KEY]" if is_pk else ""
		val = input(f"Enter {name} ({col_type}){pk_tag}: ").strip()
		
		if val == "" and is_pk and col_type.upper() == "INTEGER":
			continue
		if val == "":
			val = None
			
		col_names.append(name)
		values.append(val)
		
	# Use '?' placeholders to prevent SQL errors with quotes/apostrophes
	placeholders = ", ".join(["?"] * len(values))
	cols_joined = ", ".join(col_names)
	sql = f"INSERT INTO {table_name} ({cols_joined}) VALUES ({placeholders});"
	
	try:
		cursor.execute(sql, values)
		conn.commit()
		print("Success! Row inserted\n")
	except sqlite3.Error as e:
		print(f"SQL Error: {e}\n")
	
def delete_row(conn, cursor):
	print("==== DELETE A ROW ====\n")
	
	table_name = input("Enter table name (or 'Q' to cancel): ").strip()
	if table_name.lower() == 'q' or not table_name:
		print()
		return
		
	# Verify table exists and get column names
	cursor.execute(f"PRAGMA table_info({table_name});")
	columns_info = cursor.fetchall()
	
	if not columns_info:
		print(f"Error: Table '{table_name}' does not exist\n")
		return
		
	valid_columns = [col[1] for col in columns_info]
	print(f"Available columns: {', '.join(valid_columns)}\n")
	
	while True:
		col_name = input("Column to search for (or 'DELETE ALL' / 'Q' to cancel): ").strip()
		
		if col_name.lower() == 'q':
			print()
			return
			
		# Option to wipe all rows safely
		if col_name.upper() == "DELETE ALL":
			confirm = input(f"WARNING: Delete ALL rows in '{table_name}'? (y/n): ").strip().lower()
			if confirm == 'y':
				cursor.execute(f"DELETE FROM {table_name};")
				conn.commit()
				print(f"All rows deleted from '{table_name}'\n")
			return
			
		# Validate column name before running SQL
		if col_name not in valid_columns:
			print(f"Error: '{col_name}' is not a valid column. Try again\n")
			continue
			
		search_val = input(f"Enter value in '{col_name}' to match: ").strip()
		
		# Preview matching rows first
		cursor.execute(f"SELECT * FROM {table_name} WHERE {col_name} = ?;", (search_val,))
		matches = cursor.fetchall()
		
		if not matches:
			print(f"No rows found where {col_name} = '{search_val}'. Try again\n")
			continue
			
		print(f"\nFound {len(matches)} matching row(s):")
		for row in matches:
			print(f"{row}")
			
		confirm = input("\nDelete these row(s)? (y/n): ").strip().lower()
		if confirm == 'y':
			cursor.execute(f"DELETE FROM {table_name} WHERE {col_name} = ?;", (search_val,))
			conn.commit()
			print(f"Success! Deleted {cursor.rowcount} row(s)\n")
		else:
			print("Deletion cancelled\n")

def run_custom_sql(conn, cursor):
	print("==== RUN CUSTOM SQL ====\n")
	print("Enter your SQL statement across multiple lines (end with ';' to run, or 'Q' to cancel):")
	
	lines = []
	while True:
		prompt = "SQL> " if not lines else "...> "
		line = input(prompt).strip()
		
		if line.lower() == 'q' and not lines:
			print()
			return
		if not line:
			continue
			
		lines.append(line)
		if line.endswith(";"):
			break
			
	query = " ".join(lines)
	try:
		cursor.execute(query)
		conn.commit()
		rows = cursor.fetchall()
		for row in rows:
			print(row)
		print()
	except sqlite3.Error as e:
		print(f"SQL Error: {e}\n")
		
def csv_automation(conn, cursor):
	# Pick the File and Table
	while True:
		filename = input("Enter stem of your .csv file ('Q' to quit): ")
		
		if filename == "Q":
			print("\nCancelled CSV Automation.\n")
			return
			
		filename = filename + ".csv"
			
		try:
			with open(filename):
				break
		except FileNotFoundError:
			print("\nError: CSV file doesn't exist.\n")
	
	# List existing tables
	cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
	# Extract the table names from the list of tuples
	tables = [row[0] for row in cursor.fetchall()]
	print("\nAvailable tables:")
	print(tables, end="\n\n")
	
	# Ask user which table to import into
	table = input("Enter name of table to import into: ")
	
	# Validate against schema
	cursor.execute(f"PRAGMA table_info({table});")
	columns_info = cursor.fetchall()
	valid_columns = [col[1] for col in columns_info]
	
	if not columns_info:
		print(f"\nError: Table '{table}' does not exist\n")
		return
	
	# Read the header
	with open(filename, mode="r", newline="", encoding="utf-8") as f:
		reader = csv.reader(f)
		
		# Grab Row 1 as a list of strings (e.g., ['title', 'author', 'year'])
		# Also advances the reader so the upcoming loop starts on Row 2
		headers = next(reader, None)
		
		if headers is None:
			print("Error: CSV file is empty.")
			return
			
		if headers != valid_columns:
			print(f"Error: Header doesn't match the columns ({valid_columns}) of the table {table}.")
			return
	
		# Build the query dynamically
		cols_str = ", ".join(headers)
		placeholders = ", ".join(["?"] * len(headers))
		sql = f"INSERT INTO {table} ({cols_str}) VALUES ({placeholders})"
	
		# Loop and insert
		# Now looping over 'reader' will automatically start at Row 2
		for row in reader:
			try:
				conn.execute(sql, row)
				conn.commit()
			except sqlite3.Error as e:
				print(f"\nSQL Error:{e}\n")
				return
		
		print(f"\nSuccessfully imported the data from {filename} into the '{table}' table.\n")

def main():
	print("If you already have a database, check that this tool is in the same directory as it.")
	print("Else, a new and empty database will be created.\n")
	
	# Get the database filename
	filename = input("Enter the stem of your .db file: ")
	filename = filename + ".db"
	
	try:
		with open(filename):
			print("\nFile exists.\nConnecting...\n")
	except FileNotFoundError:
		print("\nFile doesn't exist.\nCreating empty one.\nConnecting...\n")

	# Connects to your database file (creates it if it doesn't exist)
	conn = sqlite3.connect(filename)
	cursor = conn.cursor()
	
	while True:
		print("==== HOME ====\n")
		print("[1] See tables")
		print("[2] Create new table")
		print("[3] Drop table")
		print("[4] Query table")
		print("[5] Update column information")
		print("[6] Insert row to table")
		print("[7] Delete row of table")
		print("[8] Run custom SQL")
		print("[9] CSV Automation")
		
		action = input("\nSelect action (1-9) or 'Q' to quit: ").lower()
		print()
		
		if action == "1":
			see_tables(conn, cursor)
			
		elif action == "2":
			create_table(conn, cursor)
			
		elif action == "3":
			drop_table(conn, cursor)
				
		elif action == "4":
			query_table(conn, cursor)
				
		elif action == "5":
			update_column(conn, cursor)
			
		elif action == "6":
			insert_row(conn, cursor)
			
		elif action == "7":
			delete_row(conn, cursor)
			
		elif action == "8":
			run_custom_sql(conn, cursor)
			
		elif action == "9":
			csv_automation(conn, cursor)
			
		elif action == "q":
			print("\nExiting the program...")
			break
			
		else:
			print("Invalid action. Try again\n")
	
	
	
	

if __name__ == "__main__":
	main()
