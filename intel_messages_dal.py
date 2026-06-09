import mysql.connector
from logger import logger


class IntelMessagesDAL:
    VALID_CLASSIFICATIONS = ('unclassified', 'confidential', 'secret','top_secret')

    def __init__(self, host: str, user: str, password: str, database: str,logger: Logger):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.logger = logger
        self.port = 3306
        self.conn = None
    def get_conn(self):
        conn = mysql.connector.connect(
            host = self.host,
            user = self.user,
            password = self.password,
            port = self.port,
            database = self.database
        )
        self.conn = conn
        return conn
    def setup(self):
        conn = self.get_conn()
        curs = conn.cursor()
        curs.execute(
    """CREATE TABLE IF NOT EXISTS intel_messages(
    id             INT                   AUTO_INCREMENT PRIMARY KEY,
    unit           VARCHAR(100)          NOT NULL,
    classification ENUM('unclassified','confidential','secret','top_secret'),
    content        TEXT                  NOT NULL,
    source         VARCHAR(100),
    created_at     DATETIME              DEFAULT NOW()
);"""
) 
        conn.commit()
        conn.close()
    def get_schema(self) ->list[dict]:
        conn = self.get_conn()
        curs = conn.cursor()
        curs.execute('DESCRIBE intel_messages')
        rows = curs.fetchall()
        r = [{'column':row[0],'type':row[1]} for row in rows]
        self.close()
        return r
    def get_all(self) ->list[dict]:
        conn = self.get_conn()
        curs = conn.cursor(dictionary=True)
        curs.execute('SELECT * FROM intel_messages')
        data = curs.fetchall()
        self.close()
        return data 
    def get_by_id(self,message_id:int) ->dict | None:
        conn = self.get_conn()
        curs = conn.cursor(dictionary=True)
        curs.execute('SELECT * FROM intel_messages WHERE id = %s',(message_id,))
        data = curs.fetchall()
        if data:
           return data 
        self.close()
        return None
    def create(self, unit: str, classification: str, content: str, source: str| None) -> int:
        conn = self.get_conn()
        curs = conn.cursor(dictionary=True)
        curs.execute('INSERT INTO intel_messages (unit,classification,content,source) VALUES (%s,%s,%s,%s)',(unit,classification,content,source))
        conn.commit()
        self.close()
        return curs.lastrowid

    def update(self, message_id: int, data: dict) -> bool:
        conn =  self.get_conn()
        curs = conn.cursor(dictionary=True)
        curs.execute('SELECT * FROM intel_messages WHERE id = %s',(message_id,))
        ch =  curs.fetchall()
        if not ch:
            return False
        parts = [f'{key} = %s' for key in data.keys()]            
        parts = ', '.join(parts)
        qu = f'UPDATE intel_messages SET {parts} WHERE id = %s'
        values = list(data.values()) + [message_id]
        curs.execute(qu,values)
        conn.commit()
        self.close()
        return True

    def delete(self, message_id: int) -> bool:
        conn = self.get_conn()
        curs = conn.cursor(dictionary=True)
        curs.execute('DELETE FROM intel_messages WHERE id = %s',(message_id,))
        if curs.rowcount > 0:
            conn.commit()
            return True
        self.close()
        return False

    def get_by_unit(self, unit: str) -> list[dict]:
        conn = self.get_conn()
        curs = conn.cursor(dictionary=True)
        curs.execute('SELECT * FROM intel_messages WHERE unit = %s ORDER BY unit DESC;',(unit,))
        data = curs.fetchall()
        self.close()
        return data

    def get_by_classification(self, classification: str) -> list[dict]:
        conn = self.get_conn()
        curs = conn.cursor(dictionary=True)     
        curs.execute('SELECT * FROM intel_messages WHERE classification = %s',(classification,))
        data = curs.fetchall()
        
        self.close()
        return data
    def get_by_unit_and_classification(self, unit: str, classification: str) -> list[dict]:
        conn = self.get_conn()
        curs = conn.cursor(dictionary=True)  
        curs.execute('SELECT * FROM intel_messages WHERE unit = %s AND classification = %s',(unit,classification)) 
        data = curs.fetchall()
        self.close()
        return data
    def get_distinct_units(self) -> list[str]:
        conn = self.get_conn()
        curs = conn.cursor()
        curs.execute('SELECT DISTINCT unit FROM intel_messages')
        data = curs.fetchall()
        self.close()
        return [d[0] for d in data]

    def search_content(self, term: str) -> list[dict]:
        conn = self.get_conn()
        curs = conn.cursor(dictionary=True)
        term = f'{term}%'
        curs.execute('SELECT * FROM intel_messages WHERE content LIKE %s ORDER BY id DESC',(term,))
        data = curs.fetchall()
        self.close()
        return data        

    def get_missing_source(self) -> list[dict]:
        conn = self.conn
        curs = conn.cursor(dictionary=True)
        curs.execute('SELECT * FROM intel_messages WHERE source IS NULL')
        data = curs.fetchall()
        self.close()
        return data
    def close(self):
        self.conn.cursor().close()
        self.conn.close()
             
          
if __name__ == '__main__':
   con = IntelMessagesDAL('localhost','root','root','soldiers_db',logger)
   conn = con.get_conn()
   #print(con.get_schema())
#    print(con.get_all())
#    print(con.get_by_id(15))
#    #print(con.create('8200','unclassified','hi','home'))
#    d = {'unit':'832'}
#    #print(con.update(2234,d))
#    print(con.delete(15))
#    print(con.get_by_id(15))
#    print(con.get_by_unit('8200'))
#    print(con.get_by_unit_and_classification('8200','secret'))
#    print(con.get_distinct_units())
#    #print(con.close())
#    print(con.search_content('s'))
