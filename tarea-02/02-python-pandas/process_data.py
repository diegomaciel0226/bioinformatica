import pandas as pd

# Leer el archivo CSV
df = pd.read_csv("data.csv")

# Mostrar los datos originales
print("Datos cargados:")
print(df)

# Mostrar estadísticas descriptivas
print("\nEstadísticas descriptivas:")
print(df.describe())

print("\nVersión actualizada del análisis")