# Farol de crédito por safra

Exemplo independente e sintético. Não copia notebooks, tabelas, resultados ou regras de nenhuma empresa. Compara K-Means com e sem PCA e uma regra de uso de limite, sempre com a mesma capacidade de contato. Os números do teste não representam ganhos reais nem uma PD calibrada.

No VS Code, abra `farol.ipynb` e selecione o interpretador do ambiente aprovado. A partir desta pasta, use:

```powershell
python -m pip install -r requirements.txt
python -B -m unittest discover -s . -p "teste_*.py" -q
```

O notebook roda sem consultar Databricks, Jira, modelos de IA ou serviços externos. O teste verifica volume igual, separação temporal e que alterar os rótulos futuros não muda a segmentação nem a ordem usada na avaliação.
