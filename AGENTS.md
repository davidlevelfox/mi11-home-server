# Orientações para agentes de IA

Leia [README.md](README.md), [docs/reproducao.md](docs/reproducao.md) e [CONTRIBUTING.md](CONTRIBUTING.md) antes de revisar a instalação ou sugerir alterações.

- Use `venus`, a build da ROM e o `kernelrelease` como parâmetros de compatibilidade. Confirme esses dados antes de extrapolar o procedimento a outro aparelho ou versão.
- Comece pelo primeiro teste que falhou. Prefira inspeção de configuração, estado e logs antes de sugerir mudanças.
- Verifique se cada comando deve rodar no computador, no Android, no Alpine do daemon ou em um contêiner. Os caminhos de montagem pertencem ao ambiente do daemon.
- Preserve a configuração de rede e o acesso administrativo do aparelho. Para mudanças no boot, confirme modelo, build, slot, imagens de recuperação e autorização explícita.
- Use apenas exemplos genéricos e logs anonimizados em commits, issues e pull requests.
- Diferencie validação estática, teste em contêiner e teste em aparelho real. Registre comandos, resultado observado e limitação da evidência.
- Para alterações em Compose, execute `docker compose -f compose.yaml config --quiet`. Para alterações no inicializador, execute `sh -n docker/engine-launch.sh`. Mantenha os exemplos do README alinhados aos caminhos e às portas do código.
