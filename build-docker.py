#!/usr/bin/env python3
"""
Build Docker Script para Windows/Linux/Mac - Kubernetes Autoscaling Test
"""

import os
import subprocess
import sys
import time
from pathlib import Path

# CONFIGURAÇÃO - ALTERE AQUI
DOCKER_USER = "cleilsoncgb"  # SEU USUARIO DO DOCKER HUB
DOCKER_TAG = "latest"


def run_command(cmd, cwd=None, check=True):
    """Executa comando com output colorido"""
    print(f"🔄 Executando: {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd, check=check,
                            capture_output=False, text=True)
    return result


def check_docker():
    """Verifica se Docker está rodando"""
    try:
        result = subprocess.run("docker --version", shell=True,
                                capture_output=True, text=True, check=True)
        print(f"✅ Docker OK: {result.stdout.strip()}")
        return True
    except:
        print("❌ Docker não encontrado ou não está rodando!")
        print("Inicie Docker Desktop e tente novamente.")
        return False


def login_docker():
    """Login no Docker Hub"""
    print("🔐 Login Docker Hub (opcional):")
    result = run_command("docker login", check=False)
    if result.returncode != 0:
        print("⚠️  Sem login - só imagens locais")


def build_image(dockerfile, app_name, image_name):
    print(f"\n🏗️  Building {app_name}...")
    cmd = f"docker build -f {dockerfile} -t {DOCKER_USER}/autoscaling-{image_name}:{DOCKER_TAG} ."
    run_command(cmd)

    # Teste PRODUÇÃO com Gunicorn
    test_cmd = f"docker run --rm {DOCKER_USER}/autoscaling-{image_name}:{DOCKER_TAG} curl -f http://localhost:8080/health || curl -f http://localhost:8080/health"
    print(f"🧪 Testando {app_name} (Gunicorn)...")
    run_command(test_cmd, check=False)

    print(f"✅ {app_name} build concluído!")


def push_image(image_name):
    """Push para Docker Hub"""
    print(f"\n📤 Pushing {image_name}...")
    cmd = f"docker push {DOCKER_USER}/autoscaling-{image_name}:{DOCKER_TAG}"
    run_command(cmd)


def main():
    print("🚀 Kubernetes Autoscaling Test - Docker Build")
    print("=" * 60)

    # Verificações
    if not check_docker():
        sys.exit(1)

    # Login
    login_docker()

    # Lista de apps
    apps = [
        ("Dockerfile.cpu", "cpu_stressor", "cpu"),
        ("Dockerfile.mem", "mem_stressor", "mem"),
        ("Dockerfile.msg", "msg_broker", "msg")
    ]

    # Build todas as imagens
    for dockerfile, app_name, image_name in apps:
        if not Path(dockerfile).exists():
            print(f"❌ {dockerfile} não encontrado!")
            continue

        build_image(dockerfile, app_name, image_name)

    # Push todas (pergunta confirmação)
    print("\n📤 Deseja fazer PUSH para Docker Hub? (y/N)")
    choice = input().lower().strip()

    if choice == 'y':
        for _, _, image_name in apps:
            push_image(image_name)
        print("\n🎉 TODAS IMAGENS PUSHED!")
    else:
        print("\n✅ Imagens locais prontas para uso!")

    print("\n📋 Próximo passo: kubectl apply -f k8s-deploy.yaml")
    print("💡 Lembre-se de alterar SEU_USUARIO no k8s-deploy.yaml")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Cancelado pelo usuário")
    except Exception as e:
        print(f"\n💥 Erro: {e}")
        sys.exit(1)
