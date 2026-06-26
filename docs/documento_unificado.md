# Plano de Desenvolvimento - Drone UERJBotz
**Data:** Reunião 25-06-2026  
**Líderes:** Marcos Mendonça | Humberto Pellegrino  
**Orientadores:** Prof. Guilherme Abelha | Prof. Téo Revoredo

**GitHub:** https://github.com/UERJBotz/Drone

**Stack Técnico:** Pixhawk 2.4.8 (PX4) → Raspberry Pi 5 → ROS2 | Python → MAVROS → OpenCV/YOLO

**Ambiente:** Mission Planner | QGroundControl

**Simulador:** *Gazebo*

**Estrutura:**
- Organização da Equipe Ativa -> ✅
- Tarefas -> *Unificadas*
- Reuniões Periódicas -> *Quinzenal*
- Testar o Drone (Fonseca Telles + Quadra) -> ✅
- Consolidação do Plano de Desenvolvimento -> ✅
- Prazos -> *Não marcados*
- Recursos -> *Controlados* 
---

## 📋 Resumo Executivo

O drone está **parcialmente pronto em RC**. Os próximos passos integram a stack de autonomia (ROS2/MAVROS) e visão computacional.

**Duração total estimada:** X semanas  

---

## 🔧 FASE 1: Estabilização RC & Integração Hardware

**Objetivo:** Drone 100% funcional em RC + hardware eletrônico pronto para Fase 2

### Eletrônica
**Responsáveis:** Humberto | Wel | Aspira

#### ✅ Tarefas Iniciais
- **ArduPilot → PX4 | *Mission Planner → QGroundControl***
- **Análise estrutural eletrônica → *rearranjo de fios |  rearranjo de ESCs***
- **Recalibração geral do Drone no *QGroundControl***

#### ✅ Tarefa 1.1 - Calibração completa do Pixhawk
- **O quê:** Verificar e confirmar calibração do acelerômetro, giroscópio e bússola
- **Como:** 
  - Abrir Mission Planner
  - Conectar via USB-TTL (UART)
  - Menu `Initial Setup` → `Mandatory Hardware`
  - Recalibrar cada eixo se necessário
  - Documentar valores (screenshot)
- **Produto:** Relatório de calibração com valores finais
- **Tempo estimado:** X dias

#### ✅ Tarefa 1.2 - Implementar Kill Switch padrão
- **O quê:** Instalar um botão de emergência (padrão competição CBR)
- **Como:**
  - Opcão A: Adaptador para bateria (mais simples) - recomendado
  - Opcão B: Integração direta com Pixhawk via pino GPIO
  - Testar múltiplas vezes em voo
- **Produto:** Switch funcionando em 100% das ativações
- **Tempo estimado:** X dias

#### ✅ Tarefa 1.3 - Testes completos em Mission Planner
- **O quê:** Simular voos em SITL (Software In The Loop) antes de testes reais
- **Como:**
  - Mission Planner → Simulation
  - Criar missão de teste (quadrado 50m × 50m)
  - Testar modos: Loiter, RTH, Guided
  - Registrar tempos de resposta
- **Produto:** Log de simulação validando todos os modos
- **Tempo estimado:** X dias

**Checkpoint Eletrônica [Fase 1]:** Drone responde em <100ms em todos os modos. Kill Switch nunca falha.

---

### Mecânica
**Responsáveis:** Ângelo | Matheus

#### ✅ Tarefas Iniciais
- **Remodelar suporte Pixhawk e reimprimir (*adaptar modelo atual que já está no Onshape*)**
- **Modelar suporte (andaime) para:**
	- *Raspberry PI 5*
	- *GPS*
	- *Receptor*
- **Analisar modelo principal do Drone e entender como editar (*modelo está no Onshape*)**


#### ✅ Tarefa 1.4 - Análise estrutural completa
- **O quê:** Inspeção e definição final do layout
- **Decisões críticas:**
  - **Câmeras:** 1 (downward-facing + gimbal (suporte rotativo)) ou 2 (downward + forward)?
    - 1 câmera = mais leve, modular
    - 2 câmeras = detecção simultanea de QR Codes + obstáculos
  - **Sistema de coleta:** Gancho | Imã
  - **Andaime de suporte:** Para QR Code Detection | Payload Delivery | Melhor sustentação
- **Entrega:** Relatório com decisões finais + justificativa técnica
- **Tempo estimado:** X dias
- **📌 Decisão recomendada:** 1 câmera downward + suporte rotativo (gimbal básico) = bom custo-benefício

#### ✅ Tarefa 1.5 - Troca de hélices para tamanho padrão CBR
- **O quê:** Substituir hélices atuais por 7 polegadas (padrão competição)
- **Como:**
  - Desmontar hélices atuais
  - Instalar 7" (manter mesmo tipo: bipale ou tripale)
  - Rebalancear (verificar em voo: desvio lateral?)
  - Testar autonomia (bateria saudável?)
- **Especificação:** 7 polegadas, torque compatível com motores atuais
- **Tempo estimado:** X dias
- **Nota:** Testar em voo estacionário de subida e descida antes de missões

#### ✅ Tarefa 1.6 - Fixador estrutural para Pixhawk
- **O quê:** Suporte mecânico robusto (amortecimento de vibrações)
- **Como:**
  - Desenhar em OnShape: mount plate com 4 furos
  - Material: alumínio ou ABS 3D-printado
  - Incluir rubber dampers (amortecedores) nos 4 pontos
  - Testar em voo: zero vibração detectável no IMU
- **Produto:** Fixador físico instalado e funcional
- **Tempo estimado:** X dias (inclui tempo de impressão)

**Checkpoint Mecânica [Fase 1]:** Drone passa em teste de vibração (IMU log <0.1g rms em pairar).

---

### Visão Computacional
**Responsáveis:** Marcos | Bruno | William

#### ✅ Tarefas Iniciais
- **Leitura de QRCodes + Código de Barras**
- **Leitura de Helipontos → *imprimir imagem colorida ou achar dataset***
- **Pré-treinamento modelo YOLO → *YOLOv9 | YOLOE***
- **Preparar pós-telemetria Pixhawk-Raspberry → *instalar Linux Ubuntu Server 24.04 LTS | instalar ROS2 | testar protocolo MAVROS***

#### ✅ Tarefa 1.7 - Setup da câmera (calibração físico)
- **O quê:** Montar e testar câmera no drone
- **Especificações:** Qual câmera? (USB, CSI ribbon, MIPI?)
  - Recomendação: CSI Ribbon Camera 5MP (Raspberry Pi oficial) = baixa latência
- **Como:**
  - Montar suporte (Ângelo/Luiz)
  - Conectar ao Raspberry Pi 5 (port CSI-0)
  - Verificar conexão: `libcamera-hello --preview`
  - Testar frame rate: 30 fps @ 640×480
- **Produto:** Câmera funcionando, frame rate documentado
- **Tempo estimado:** X dias

#### ✅ Tarefa 1.8 - Calibração OpenCV + Distortion Removal
- **O quê:** Remover distorção de lente (chromatic aberration, barrel distortion)
- **Como:**
  - Usar OpenCV calibration checkerboard (9×6 ou 10×7)
  - Tirar 30+ fotos do padrão em ângulos variados
  - Executar `cv.calibrateCamera()`
  - Salvar matriz de calibração (.yaml)
- **Produto:** `camera_calibration.yaml` com matriz K e coeficientes de distorção
- **Tempo estimado:** X dias
- **Código referência:** OpenCV documentation (cv::fisheye::calibrate)

#### ✅ Tarefa 1.9 - Testes iniciais de processamento de imagem
- **O quê:** Validar latência e qualidade de processamento
- **Pipeline:**
  ```
  Camera → Undistort → Resize (480p) → Convert RGB → Save frame
  Medir: latência ponta-a-ponta (target: <200ms)
  ```
- **Teste:** Rodar por 5 min (300 frames) e validar zero crashes
- **Produto:** Script `image_processor.py` + relatório de latência
- **Tempo estimado:** X dias

**Checkpoint Visão Computacional [Fase 1]:** Câmera roda estabilizada por 5 min, latência <200ms.

---

## 📡 FASE 2: Integração ROS2 + MAVROS 

**Objetivo:** Comunicação **bidirecional** Pixhawk ↔ Raspberry Pi funcional

### Eletrônica
**Responsáveis:** Humberto | Aspira | Wel

#### ✅ Tarefa 2.1 - Conexão UART Pixhawk ↔ Raspberry Pi 5
- **O quê:** Estabelecer link MAVLink via UART
- **Hardware:**
  - Pixhawk UART: `TELEM2` (TX4, RX4) em 921600 baud
  - Raspberry Pi 5: GPIO 14 (TX) / GPIO 15 (RX) = UART0
  - Nível lógico: 3.3V (compatível)
- **Conexões:**
  ```
  Pixhawk TELEM2_TX (5V tolerant) → RPi GPIO15 (RX)
  Pixhawk TELEM2_RX → RPi GPIO14 (TX)
  Pixhawk GND → RPi GND
  ```
- **Teste:** `python3 -m serial.tools.list_ports` detecta `/dev/ttyAMA0`
- **Produto:** UART funcionando, serial test OK
- **Tempo estimado:** X dias

#### ✅ Tarefa 2.2 - Validar protocolo MAVLink
- **O quê:** Confirmar que Pixhawk está transmitindo heartbeats MAVLink
- **Como:**
  - Usar `mavproxy.py` no Raspberry Pi
    ```bash
    mavproxy.py --master=/dev/ttyAMA0:921600 --console
    ```
  - Verificar: `HEARTBEAT received` a cada 1s
  - Checar velocidade de upload (bits/s)
- **Produto:** Captura de heartbeats + screenshot do console
- **Tempo estimado:** X dias

**Checkpoint Eletrônica [Fase 2]:** Drone responde a comandos MAVLink (ARM, DISARM, TAKEOFF testados em SITL).

---

### Mecânica
**Responsáveis:** Ângelo | Matheus

#### ✅ Tarefa 2.3 - Suporte estrutural para câmera (execução)
- **O quê:** Implementar o design da Tarefa 1.4
- **Se 1 câmera:** Suporte downward-facing simples (1 liberdade = altura)
- **Se 2 câmeras:** Suporte dual (1 down + 1 forward) com bracket
- **Teste:** Câmera move <5mm em voo (testar em hover 30s)
- **Produto:** Suporte montado, testado, fotos para documentação
- **Tempo estimado:** X dias

#### ✅ Tarefa 2.4 - Atualizar modelo OnShape com arquitetura final
- **O quê:** Incluir no assembly CAD:
  - Pixhawk + fixadores vibracionais
  - Câmera(s) + suportes
  - Bateria (posição de CG)
  - Kill Switch
  - Raspberry Pi 5 (futura Fase 3)
  - Terminais de sensores (LiDAR placeholder)
- **Entrega:** Assembly .step com bill of materials (BOM) atualizado
- **Tempo estimado:** X dias
- **Nota:** Este modelo será a baseline para qualquer competição

**Checkpoint Mecânica [Fase 2]:** Modelo OnShape 100% atualizado, drone fisicamente estável (CG teste com barbante).

---

### Visão Computacional
**Responsáveis:** Marcos | Bruno | William

#### ✅ Tarefa 2.5 - Setup básico ROS2 node
- **O quê:** Criar nó que publica frames de câmera como tópico ROS2
- **Stack:**
  - ROS2 Jazzy
  - package: `drone_vision`
  - nó: `camera_node`
- **Como:**
  ```bash
  mkdir -p ~/ros2_ws/src/drone_vision/drone_vision
  colcon build
  ros2 run drone_vision camera_node
  ```
- **Produto:**
  ```python
  # camera_node.py
  - Lê frames de câmera (OpenCV)
  - Publica em tópico `/camera/raw` (sensor_msgs/Image)
  - Loga latência a cada frame
  ```
- **Tempo estimado:** X dias
- **Template:** Usar `rclpy` (Python ROS2 client library)

#### ✅ Tarefa 2.6 - Publisher ROS2 de imagens
- **O quê:** Garantir que frames fluem corretamente pelo barramento ROS2
- **Teste:**
  ```bash
  ros2 topic list              # Deve listar /camera/raw
  ros2 topic echo /camera/raw  # Visualiza meta-dados
  ```
- **Validação:** 30 fps sustentado por 2 minutos (sem drops)
- **Produto:** Script `test_camera_node.py` que valida throughput
- **Tempo estimado:** X dias

**Checkpoint Visão Computacional [Fase 2]:** `ros2 topic echo /camera/raw` mostra 30 fps contínuos.

---

## 🤖 FASE 3: Autonomia & Inteligência

**Objetivo:** Detecção de objetos (QR codes, heliponto) + navegação com LiDAR

### Eletrônica
**Responsáveis:** Humberto | Wel | Aspira

#### ✅ Tarefa 3.1 - Integração do Intel RealSense D435i (LiDAR)
- **O quê:** Montar sensor de profundidade + IMU integrado
- **Hardware:**
  - Intel RealSense D435i (RGB + Stereo depth + IMU acelerômetro/giroscópio)
  - Conexão: USB 3.0 (requer power budget cuidado!)
- **Como:**
  - Conectar ao Raspberry Pi 5 via USB 3.0 hub (alimentado externamente)
  - Instalar SDK: `librealsense2` (v2.54.2 conforme especificado)
  - Teste: `realsense-viewer` mostra streams RGB + depth
- **Teste de corrente:** Medir consumo total (Pixhawk + RPi5 + RealSense + câmera) → deve ser <4A @ 5V
- **Produto:** RealSense funcionando, depth stream válido (range 0.1m-8m)
- **Tempo estimado:** X dias
- **⚠️ Crítico:** Validar que peso total não excede limite de competição

#### ✅ Tarefa 3.2 - Calibração LiDAR + sincronização de dados
- **O quê:** Garantir que LiDAR + câmera + IMU estão temporalmente sincronizados
- **Como:**
  - RealSense auto-sincroniza RGB e depth
  - Testar latência entre `camera_node` (câmera CSI) e RealSense
  - Implementar time synchronizer em ROS2 se latência > 100ms
- **Produto:** Timestamp validation log (RGB vs Depth vs camera CSI: diferença <50ms)
- **Tempo estimado:** X dias

**Checkpoint Eletrônica [Fase 3]:** Drone voa com RealSense + câmera + sensores, bateria aguenta >12 min de voo.

---

### Mecânica
**Responsáveis:** Ângelo | Matheus

#### ✅ Tarefa 3.3 - Suporte estrutural para LiDAR
- **O quê:** Montar RealSense em posição frontal (melhor FoV para detecção)
- **Design:**
  - Suporte 3D-printado com vibration dampers (borracha)
  - Posição: acima da câmera CSI (vertical), viewing angle 30° downward
  - Cabagem USB 3.0 blindada (minimizar interferência RF do Pixhawk)
- **Teste:** Verificar que LiDAR tem 120°+ horizontal FOV sem obstruções
- **Produto:** Suporte montado, CAD atualizado
- **Tempo estimado:** X dias

#### ✅ Tarefa 3.4 - Teste de peso & CG final
- **O quê:** Validar que drone está dentro dos limites de competição
- **Procedimento:**
  - Pesar drone completo (target: <2.5kg para a maioria das competições)
  - Teste de CG: balancear com barbante no ponto de suspensão
  - CG deve estar 5-10cm atrás do ponto de sustentação das hélices
- **Produto:** Certificado de peso + foto de CG test
- **Tempo estimado:** X dias

**Checkpoint Mecânica [Fase 3]:** Drone passa em teste de CG e peso (conforme regulamento CBR).

---

### Visão Computacional
**Responsáveis:** Marcos | Bruno | William

#### ✅ Tarefa 3.5 - Pipeline YOLO para detecção de QR codes
- **O quê:** Identificar QR codes em imagens aéreas
- **Stack:**
  - YOLO v9-t (modelo para Raspberry Pi 5)
  - Treinamento custom: QR code detection dataset (sua arena)
- **Processo:**
  1. **Coleta de dados:** Tirar 200+ imagens de QR codes em sua arena (várias altitudes, ângulos)
  2. **Anotação:** Usar Roboflow ou LabelImg para bbox annotations
  3. **Treinamento:** 
     ```bash
     yolo detect train data=qr_code_data.yaml model=yolov8n.pt epochs=50
     ```
  4. **Integração ROS2:**
     ```python
     # qr_detector_node.py
     - Subscreve /camera/raw
     - Roda YOLO inference
     - Publica detecções em /qr_detections (custom msg)
     ```
- **Produto:** `qr_detector_node` funcionando >15 FPS
- **Tempo estimado:** X dias (inclui coleta de dados)
- **📌 Dica:** Usar o espaço da SATS (Fonseca Telles - UERJ) para coleta de dados reais

#### ✅ Tarefa 3.6 - SLAM com LiDAR + visão
- **O quê:** Mapeamento simultâneo (SLAM) usando RealSense + câmera
- **Stack:**
  - ORB-SLAM3 (visão) + ICP (LiDAR) em paralelo
  - ROS2 package: `rtabmap_ros` (mais simples que ORB-SLAM para iniciantes)
- **Como:**
  ```bash
  ros2 launch rtabmap_ros rtabmap.launch.py
  ```
- **Teste:** 
  - Dar uma volta com o drone (controlado manualmente por 2 min)
  - Verificar se o mapa gerado fecha de forma consistente (loop closure)
  - Visualizar em RViz
- **Produto:** Mapa 3D `.ot` (octree) demonstrando loop closure
- **Tempo estimado:** X dias
- **Dificuldade:** 🔴 ALTA

#### ✅ Tarefa 3.7 - Node de navegação autônoma
- **O quê:** Dado um waypoint, o drone navega autonomamente evitando obstáculos
- **Stack:**
  - ROS2 Nav2 (navigation stack)
  - Entrada: waypoint (lat/lon/alt)
  - Saída: comandos de velocidade para MAVROS
- **Integração:**
  ```
  ROS2 Nav2 ← Local costmap (LiDAR/camera) ← RealSense
                                            ← Mapa global (SLAM)
            ↓
        Planner (Dijkstra/A*) → /cmd_vel → MAVROS → Pixhawk
  ```
- **Teste:** Autonomamente navegar quadrado 20m × 20m com obstáculos
- **Produto:** Log de voo autônomo com sucesso
- **Tempo estimado:** 5-7 dias
- **⚠️ Crítico:** Testar com failsafe (se perder sinal GPS/visão → RTH automático)

#### ✅ Tarefa 3.8 - Integração MAVROS para comandos de posição
- **O quê:** ROS2 envia waypoints ao Pixhawk via MAVROS
- **Conexão de dados:**
  ```
  ROS2 Nav2 publica geometry_msgs/PoseStamped
         ↓
  MAVROS subscreve e converte para MAVLink SET_POSITION_TARGET_GLOBAL_INT
         ↓
  Pixhawk executa trajetória
  ```
- **Teste:** Comando ROS2 para pousar, decolar, ir a posição GPS
- **Produto:** Script `send_waypoint.py` que envia comando, log de execução
- **Tempo estimado:** X dias

**Checkpoint Visão Computacional [Fase 3]:** 
- ✅ YOLO detecta QR codes >95% accuracy em imagens de teste
- ✅ SLAM mapeia arena com <0.5m erro de fechamento
- ✅ Nav2 navega 20m autonomamente sem crashes

---

## 🎯 Critérios de Sucesso por Fase

### FASE 1 ✅
- [ ] Pixhawk calibrado (Mission Planner)
- [ ] Kill Switch funcionando 100/100 ativações
- [ ] Drone voa RC stável por 5 min (nenhum drift)
- [ ] Hélices 7" padrão CBR instaladas
- [ ] Câmera captura 30 fps contínuo
- [ ] OnShape atualizado com todos componentes

### FASE 2 ✅
- [ ] UART Pixhawk-RPi5 transmitindo heartbeats
- [ ] ROS2 node de câmera publicando frames
- [ ] mavproxy.py recebe comandos sem drops
- [ ] Teste SITL: ARM → TAKEOFF → LAND funciona
- [ ] Suporte estrutural da câmera passa em teste de vibração

### FASE 3 ✅
- [ ] YOLO detecta QR codes com >90% mAP em validation set
- [ ] SLAM fecha loop com <0.5m erro acumulado
- [ ] Nav2 navega 50m autônomamente sem crashes
- [ ] Failsafe (RTH) ativado corretamente
- [ ] Drone passa em teste de bateria (>12 min de voo contínuo)

---

## 🛠️ Stack Técnico - Checklist de Instalação

### Raspberry Pi 5
- [ ] OS: Ubuntu 24.04 LTS Server (ou Raspberry Pi OS Bookworm 64-bit)
- [ ] ROS2 Jazzy instalado
  ```bash
  curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key | sudo apt-key add -
  echo "deb http://packages.ros.org/ros2/ubuntu jammy main" | sudo tee /etc/apt/sources.list.d/ros2-latest.list
  sudo apt update && sudo apt install -y ros-humble-desktop
  ```

### Pixhawk + PX4
- [ ] Firmware PX4 v1.14+ (latest stable)
- [ ] QGroundControl (v4.4+)
- [ ] MAVProxy
  ```bash
  pip install MAVProxy
  ```

### OpenCV + Python
- [ ] Python 3.10+
- [ ] OpenCV 4.8+
  ```bash
  pip install opencv-python opencv-contrib-python
  ```

### ROS2 Packages (build via colcon)
- [ ] `rclpy` (Python client)
- [ ] `sensor_msgs` (Image messages)
- [ ] `rtabmap_ros` (SLAM)
- [ ] `nav2_bringup` (Navigation)
- [ ] `mavros` (drone communication)
- [ ] `mavros_msgs`

### Visão Computacional
- [ ] YOLOv9 via Ultralytics
  ```bash
  pip install ultralytics
  ```
- [ ] ORB-SLAM3 (alternativa a rtabmap)
- [ ] Intel RealSense SDK 2.54.2
  ```bash
  git clone https://github.com/IntelRealSense/librealsense.git
  cd librealsense && git checkout v2.54.2
  ```

---

## 📌 Notas Importantes

### Configuração de Baud Rate
- **UART Pixhawk → RPi:** 921600 (padrão MAVLink telemetry)
- **UART RPi → Pixhawk:** Deve ser idêntica
- **Teste:** `stty -F /dev/ttyAMA0 115200` (ou 921600)

### Gerenciamento de Poder
- Pixhawk: Power Distribution Board → 6S LiPo (nominal 22.2V)
- Raspberry Pi 5: 5V USB-C, mínimo 5A (recomendado 10A para RealSense)
- Câmera + RealSense: compartilham 5V

### Montagem Física
- **CG (Centro de Gravidade):** 5-10cm atrás do ponto de sustentação das hélices
- **Vibração:** Usar rubber dampeners (4x) no Pixhawk
- **Cabos:** Manter FFC (flat flex cable) da câmera CSI longe do Pixhawk RF

### Teste em Voo Seguro
1. **Primeiro voo:** Sem payload, sem câmera
2. **Segundo voo:** Pixhawk sozinho, câmera CSI
3. **Terceiro voo:** RealSense (validar peso)
4. **Autonomia:** Começar com RC mode, depois Loiter, depois missões autônomas

---

## ✉️ Próximas Reuniões

???

---

## 🎓 Recursos de Aprendizado

### Para Eletrônica
- ArduPilot docs: https://ardupilot.org/copter/
- Pixhawk Setup: https://ardupilot.org/copter/docs/pixhawk-setup.html
- MAVLink protocol: https://mavlink.io/
- PX4 firmware: https://docs.px4.io/main/en/config/firmware
- SLAM introduction: https://docs.mrpt.org/reference/latest/tutorial-slam-for-beginners-the-basics.html
- SAM: https://docs.ultralytics.com/pt/models/sam
- QGroundControl: http://qgroundcontrol.com/


### Para Mecânica
- OnShape tutorials: https://onshape.com/en/learn
- CFD/análise estrutural: Orientação externa ou decisão estratégica

### Para Visão Computacional

- OpenCV: https://docs.opencv.org/
- ROS2 Humble: https://docs.ros.org/en/humble/
- MAVROS: https://github.com/mavlink/mavros
- YOLOv9: https://docs.ultralytics.com/
- SLAM: https://github.com/UZ-SLAMLab/ORB_SLAM3
- Intel RealSense: https://www.intelrealsense.com/sdk-2/
- Intel RealSense Releases: https://github.com/realsenseai/librealsense/releases/tag/v2.54.2



---

**Última atualização:** 25-06-2026  

