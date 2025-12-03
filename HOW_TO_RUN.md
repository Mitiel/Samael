# Como compilar e executar o AutoRestarter

## Pré-requisitos
*   **Android Studio** instalado (versão recente).
*   Um dispositivo Android ou Emulador.

## Passos para Compilar

1.  **Abrir o Projeto:**
    *   Abra o Android Studio.
    *   Selecione "Open" e navegue até a pasta onde este código foi salvo (a pasta que contém `settings.gradle.kts`).

2.  **Sincronizar:**
    *   O Android Studio irá baixar as dependências automaticamente (Gradle Sync). Aguarde terminar.

3.  **Executar:**
    *   Conecte seu celular via USB (com Depuração USB ativada) ou inicie um Emulador.
    *   Clique no botão "Play" (Run) no topo do Android Studio.

## Configuração Obrigatória no Celular

Como este aplicativo usa funções de segurança (reiniciar/menu de energia), ele precisa ser ativado manualmente nas configurações de **Acessibilidade** do Android. O app não funcionará sem isso.

1.  Ao abrir o app pela primeira vez e tentar iniciar o timer, ele avisará que precisa de permissão.
2.  Clique em "Ir para Configurações" (ou navegue manualmente: *Configurações > Acessibilidade*).
3.  Procure por **Auto Restarter** na lista de "Aplicativos Instalados" ou "Serviços Baixados".
4.  Ative a chave do **Auto Restarter**.
5.  Permita o controle total (o Android exibirá um aviso de segurança padrão).

## Como Funciona

1.  Defina o tempo (Horas e Minutos).
2.  Clique em "Iniciar Timer".
3.  O app ficará rodando em segundo plano (uma notificação aparecerá).
4.  Quando o tempo acabar, o **Menu de Energia** do Android abrirá na tela.
5.  **Você deve clicar manualmente em "Reiniciar"** (Limitação de segurança do Android sem Root).
6.  Após reiniciar, o timer voltará a rodar automaticamente (se configurado).
