import pandas as pd
import matplotlib.pyplot as plt

# 1. Carregar dados
df1 = pd.read_csv("query_01.csv")
df2 = pd.read_csv("query_02.csv")

# 2. EDA básica
print(df1.info())
print(df1.isna().sum())

# 3. Medidas estatísticas descritivas (Salário)
stats = {
    "media": df1["SALARY"].mean(),
    "mediana": df1["SALARY"].median(),
    "minimo": df1["SALARY"].min(),
    "maximo": df1["SALARY"].max(),
}
print("Estatísticas salariais:", stats)

# 4. Exemplo de Boxplot por departamento
df1_dept = df1.dropna(subset=["DEPARTMENT_NAME", "SALARY"])
plt.figure(figsize=(10, 5))
df1_dept.boxplot(column="SALARY", by="DEPARTMENT_NAME", rot=45)
plt.title("Distribuição de Salários por Departamento")
plt.suptitle("")
plt.xlabel("Departamento")
plt.ylabel("Salário")
plt.tight_layout()
plt.savefig("graficos/boxplot_departamento.png")
plt.close()

# 5. Exemplo de Histograma de salários
plt.figure(figsize=(8, 4))
plt.hist(df2["SALARY"].dropna(), bins=15, edgecolor="black")
plt.title("Histograma de Salários")
plt.xlabel("Salário")
plt.ylabel("Quantidade de Funcionários")
plt.tight_layout()
plt.savefig("graficos/histograma_salarios.png")
plt.close()