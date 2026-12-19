# PyMySQL hace de puente para que Django hable con MySQL sin instalar compiladores.
# Si PyMySQL no está instalado (por ejemplo al probar con SQLite) simplemente se omite.
try:
    import pymysql

    pymysql.version_info = (2, 2, 1, "final", 0)
    pymysql.install_as_MySQLdb()
except ImportError:
    pass
