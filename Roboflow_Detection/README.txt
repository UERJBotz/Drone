Antes de tudo, é necessário um convite do William para entrar no projeto da Roboflow.

Para evitar commit da API Key, crie um arquivo chamado ".env", tenha python-dotenv instalado. Utilize a formatação:

=======================================
api = "CHAVEAQUI"
url = "url de onde vem a gravação"
=======================================

Sendo admin no Roboflow, dentro da Workspace "DroneCBR", Settings -> API Keys
Crie sua Private API Key e coloque-a no campo de "api"

Instale a última release da "cpu-installer" em https://github.com/roboflow/inference/releases
Antes de executar o código principal:
   - Abra o Roboflow Inference
   - Na workflow "Detectar Classes", troque "Cloud API" para "Local Device"
   - Espere confirmação de que o Inference está funcionando no terminal.