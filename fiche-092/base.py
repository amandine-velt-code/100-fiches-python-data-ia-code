"""SQLite : transaction et verrou."""
import sqlite3

con = sqlite3.connect("eau.db")
# journal WAL : lire pendant qu'un autre écrit
con.execute("PRAGMA journal_mode = WAL")
somme = "SELECT round(sum(ph), 2) FROM mesures"
print("somme des pH :",
      con.execute(somme).fetchone()[0])
try:
    with con:  # valide à la fin, annule si erreur
        con.execute("UPDATE mesures SET ph = 7")
        raise RuntimeError("panne simulée")
except RuntimeError:
    print("après la panne :",
          con.execute(somme).fetchone()[0])
# deux connexions, comme deux personnes
a = sqlite3.connect("eau.db", timeout=0)
b = sqlite3.connect("eau.db", timeout=0)
a.execute("DELETE FROM mesures WHERE rowid = 1")
try:  # b veut écrire pendant que a écrit
    b.execute("DELETE FROM mesures WHERE rowid = 2")
except sqlite3.OperationalError as e:
    print("b écrit :", e)
n = "SELECT count(*) FROM mesures"
print("b lit :", b.execute(n).fetchone()[0])
a.commit()  # a valide et libère le verrou
