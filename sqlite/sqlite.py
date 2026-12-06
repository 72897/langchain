import sqlite3
from pathlib import Path

connection = sqlite3.connect(Path(__file__).parent / "student.db")

cursor =connection.cursor()

table_info ="""
create table if not exists STUDENT(NAME VARCHAR(25), CLASS VARCHAR(25), SECTION VARCHAR(25), MARKS INT)
"""

cursor.execute(table_info)

# start clean, so running this again does not duplicate the records
cursor.execute("DELETE FROM STUDENT")

cursor.execute(""" INSERT INTO STUDENT values("kunal","Data Science", "A",90)""")
cursor.execute(""" INSERT INTO STUDENT values("harsh","Information Technology", "B",100)""")
cursor.execute(""" INSERT INTO STUDENT values("chiya","Computer Science and Engineering", "A",46)""")
cursor.execute(""" INSERT INTO STUDENT values("moto","Machine Learning", "A",97)""")
cursor.execute(""" INSERT INTO STUDENT values("honey","Artificial Intelligence", "A",32)""")


print("the inserted records are")
data = cursor.execute("""SELECT * FROM  STUDENT""")

for row in data:
  print(row)


connection.commit()
connection.close()
