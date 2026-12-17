Se o **Cros** for uma adaptação do Ash para Linux, eu manteria a correspondência entre os componentes originais e os novos nomes, sem fragmentar artificialmente o que já faz parte do Ash.

## **Mapeamento Ash → Cros**

| ChromeOS / Chromium   | Cros                | Função                        |
| --------------------- | ------------------- | ----------------------------- |
| Ash                   | **Cros Shell**      | Shell completo do desktop     |
| Ash Shell             | Cros Shell          | Ambiente gráfico e integração |
| Overview Mode         | Cros Overview       | Visão geral das janelas       |
| Desks                 | Cros Desks          | Múltiplos desktops virtuais   |
| Shelf                 | Cros Shelf          | Barra de tarefas              |
| App Launcher          | Cros Launcher       | Inicializador de aplicativos  |
| System Tray           | Cros Status         | Área de status e indicadores  |
| Quick Settings        | Cros Quick Settings | Configurações rápidas         |
| Notification Center   | Cros Notifications  | Central de notificações       |
| Window Management     | Cros Windows        | Gerenciamento de janelas      |
| Lock Screen           | Cros Lock           | Tela de bloqueio              |
| Login Screen          | Cros Login          | Tela de autenticação          |
| Wallpaper Controller  | Cros Wallpaper      | Papel de parede               |
| Display Configuration | Cros Display        | Configuração de monitores     |
| Accessibility         | Cros Accessibility  | Recursos de acessibilidade    |
| Tablet Mode           | Cros Tablet         | Interface adaptável ao toque  |

## **Arquitetura sugerida**

**Cros Shell**

Desktop Shell / Ambiente completo

**Cros WM**

Janelas e composição

**Cros Shelf**

Barra de tarefas

**Cros Launcher**

Aplicativos e busca

**Cros Overview**

Visão geral

**Cros Status**

Indicadores do sistema

**Cros Notifications**

Notificações

**Cros Settings**

Configurações

**Cros Session**

Sessões e login

**Uma distinção importante:** Ash é o shell integrado do ChromeOS, não uma coleção de aplicativos independentes. O Cros Shell deveria continuar sendo o componente principal, com os demais módulos como subsistemas internos.

Eu também manteria os nomes `Cros Shelf`, `Cros Overview` e `Cros Desks`, pois preservam a familiaridade conceitual com o ChromeOS sem reutilizar diretamente a marca.
