# Kubernetes Autoscaling Test Application

Aplicação Python completa para demonstrar **Horizontal Pod Autoscaler (HPA)** no Kubernetes com consumo controlado de CPU, Memória e comunicação entre pods.

[![Deploy to Kubernetes](https://img.shields.io/badge/Deploy-Kubernetes-green.svg)](https://kubernetes.io/)
[![Python 3.13](https://img.shields.io/badge/Python-3.13-blue.svg)](https://python.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://docker.com/)

## 🎯 Funcionalidades

- **3 Pods independentes**: CPU Stressor, Memory Stressor, Message Broker
- **HPA configurado**: Autoscaling baseado em CPU (70%) e Memória (80%)
- **Comunicação entre pods**: Troca de mensagens via HTTP
- **Endpoints de stress**: Controle granular de carga
- **Health checks**: Monitoramento completo
- **Ingress pronto**: Acesso externo configurado

## 🏗️ Arquitetura

```text
┌─────────────────┐      ┌─────────────────┐     ┌─────────────────┐
│   CPU PODs      │ ───▶ │  MSG BROKER     │◀─── │   MEM PODs      │
│  (HPA 70% CPU)  │      │   (1 réplica)   │     │ (HPA 80% MEM)   │
└─────────────────┘      └─────────────────┘     └─────────────────┘
         │                       │                       │
         └───────────┬───────────┘                       │
                    │                                    │
              ┌─────▼─────┐                      ┌───────▼──────┐
              │  Ingress  │                      │   Services   │
              └───────────┘                      └──────────────┘

```
🚀 Deploy Rápido
1. Build e Push Docker Hub
```
chmod +x build-docker.sh
sed -i 's/seuusuario/SEU_USUARIO/g' build-docker.sh k8s-deploy.yaml
./build-docker.sh
```
2. Deploy Kubernetes
```
kubectl apply -f k8s-deploy.yaml
3. Acesse via Port-Forward (teste local)
```
3. Acesse via Port-Forward (teste local)

```
# CPU Service
kubectl port-forward svc/cpu-service 8080:8080 &
curl localhost:8080/health

# Memory Service  
kubectl port-forward svc/mem-service 8081:8080 &
curl localhost:8081/health

# Message Broker
kubectl port-forward svc/msg-service 8082:8080 &
curl localhost:8082/health

```

🧪 Testes de Autoscaling

Estresse CPU (80% → Scale Up)
```
curl http://localhost:8080/cpu/0.9
# Monitore: kubectl get hpa cpu-hpa -w
 
```

Estresse Memória (300MB → Scale Up)
```
curl http://localhost:8081/mem/300
# Monitore: kubectl get hpa mem-hpa -w

 
```

Troca de Mensagens
```
# CPU envia para Message Broker
curl http://localhost:8080/send_msg

# Message Broker stats
curl http://localhost:8082/stats
```
📊 Monitoramento
```
# HPAs
kubectl get hpa

# Recursos dos pods
kubectl top pods

# Logs em tempo real
kubectl logs -l app=cpu -f

# Eventos
kubectl get events --sort-by='.lastTimestamp'

```
📁 Estrutura do Projeto
```text
├── cpu_stressor.py     # Pod CPU Stressor
├── mem_stressor.py     # Pod Memory Stressor  
├── msg_broker.py       # Message Broker
├── Dockerfile          # Multi-app Docker
├── requirements.txt    # Dependências Python
├── build-docker.sh     # Build & Docker Hub
├── k8s-deploy.yaml     # Deploy completo K8s
└── README.md           # Este arquivo
```
⚙️ Configurações HPA
```
| Componente | Métrica | Target      | Min/Max Réplicas |
| ---------- | ------- | ----------- | ---------------- |
| CPU        | 70% CPU | Utilization | 2-10             |
| MEM        | 80% MEM | Utilization | 2-10             |
| MSG        | -       | -           | 1 (fixo)         |
```
🔧 Recursos Configurados
```
CPU:    requests: 100m/128Mi    limits: 500m/256Mi
MEM:    requests: 50m/128Mi     limits: 200m/512Mi  
MSG:    requests: 50m/64Mi
```
🌐 Endpoints Disponíveis
```
| Serviço | Endpoint   | Descrição              |
| ------- | ---------- | ---------------------- |
| CPU     | /health    | Status + uso CPU       |
| CPU     | /cpu/<0-1> | Stress CPU (0.8 = 80%) |
| CPU     | /send_msg  | Envia msg para Broker  |
| MEM     | /health    | Status + uso MEM       |
| MEM     | /mem/<MB>  | Aloca memória          |
| MSG     | /health    | Status broker          |
| MSG     | /stats     | Estatísticas mensagens |
```

🛠️ Pré-requisitos
* Kubernetes 1.23+
* Docker Hub account
* kubectl configurado
* docker CLI

♻️ Cleanup
```` 
kubectl delete -f k8s-deploy.yaml
docker rmi $(docker images autoscaling-test* -q)
````
📈 Métricas Esperadas
````
# Após stress CPU 0.9
NAME         REFERENCE                TARGETS   MINPODS   MAXPODS   REPLICAS
cpu-hpa      Deployment/cpu/70%       85%/70%   2         10        5

# Após stress MEM 400MB  
mem-hpa      Deployment/mem/80%       92%/80%   2         10        4
````

🤝 Contribuições
1. Fork o projeto
2. Crie feature branch (```git checkout -b feature/nova-funcionalidade```)
3. Commit suas mudanças (```git commit -m 'Adiciona nova funcionalidade'```)
4. Push para branch (```git push origin feature/nova-funcionalidade```)
5. Abra Pull Request

📄 Licença
MIT License - veja LICENSE para detalhes.

👨‍💻 Autor (Cleilson Brito)

Desenvolvido para estudos de Kubernetes Autoscaling com Deep Learning em mente.

⭐ Star este repositório se ajudou nos seus estudos de K8s!