# Xiaomi Mi 11 como servidor doméstico

**Docker, Jellyfin e Tailscale em um Xiaomi Mi 11 com Android.**

Guia para quem já tem um **Xiaomi Mi 11 global (M2011K2G, codinome `venus`) com Evolution X e acesso root**. A configuração testada usa **Evolution X 12.2 (Android 17), build de 14/09/2026**. A partir dessa base, o Docker roda em Alpine ARM64 e hospeda uma central de mídia acessível pela rede local e pelo Tailscale.

A central de mídia é um exemplo de uso. Com o Docker funcionando, o Mi 11 também pode hospedar outras aplicações que ofereçam imagens compatíveis com `linux/arm64`.

> [!WARNING]
> Alterar a ROM, o kernel ou as imagens de boot pode apagar dados ou impedir que o aparelho volte a ligar (brick). A instalação e qualquer adaptação para outra build são por conta e risco de quem as realiza. Os responsáveis pelo projeto não se responsabilizam por danos, perda de dados ou aparelhos inutilizados.

O projeto nasceu do reaproveitamento de um Mi 11 que estava parado por causa da tela danificada e da bateria degradada. O aparelho passou a funcionar como servidor doméstico.

[Kernel pré-compilado](docs/kernel-precompilado.md) · [Etapas da instalação](#etapas-da-instalação) · [Reprodução e diagnóstico](docs/reproducao.md) · [Como contribuir](CONTRIBUTING.md) · [O que foi testado](#validação-no-aparelho-de-referência)

> [!NOTE]
> A instalação de referência foi validada em um Mi 11. O inicializador e o Compose são exemplos para adaptar ao seu aparelho. A instalação completa em um segundo Mi 11 ainda precisa ser validada.

## Arquitetura

```mermaid
flowchart TD
    subgraph mi11["Xiaomi Mi 11 · ARM64"]
        android["Android · Evolution X"] --> kernel["Kernel com suporte a contêineres"]
        kernel --> docker["Alpine · Docker Engine"]
        docker --> media["Jellyfin e serviços de mídia"]
    end
    cliente["Computador na rede Tailscale"] --> acesso["Túnel SSH"]
    acesso --> media
```

| Arquivo | Uso |
|---|---|
| [Configuração do kernel](kernel/venus-docker.config) | Opções adicionais para habilitar contêineres. |
| [Configurações completas de referência](docs/reproducao.md#como-o-kernel-de-referência-foi-preparado) | Configuração original da ROM e configuração final da compilação, para comparação. |
| [Extrator das imagens de referência](kernel/extract-reference-images.sh) | Confere o ZIP oficial e extrai as partições necessárias para preparar a recuperação. |
| [Inicializador do Docker](docker/engine-launch.sh) | Prepara o ambiente Alpine e inicia o daemon. |
| [Compose de exemplo](compose.yaml) | Sobe Jellyfin, qBittorrent, Radarr, Sonarr, Prowlarr e Bazarr. |

## Por onde começar

| Seu aparelho | Próxima etapa |
|---|---|
| Mi 11 com a build de referência e root | [Confirme a build e o root](#1-confirmar-a-build-e-o-root). Se precisar preparar o kernel, siga a etapa 2. |
| Mi 11 com kernel compatível e root | Siga os [passos para montar e testar o ambiente Docker](docs/reproducao.md#2-montar-o-ambiente-alpine-e-docker). |
| Docker e Compose funcionando | Vá direto para [subir a central de mídia](#4-subir-a-central-de-mídia). |
| Outra ROM, outra build da Evolution X ou root pendente | Consulte a [preparação opcional da ROM e do Magisk](docs/rom.md). |

## Ambiente de referência

| Componente | Configuração usada |
|---|---|
| Aparelho | Xiaomi Mi 11 M2011K2G, `venus`, ARM64 |
| ROM | Evolution X 12.2, Android 17, build de 14/09/2026 |
| Kernel | Linux 5.4.302, fonte da Evolution X na revisão `73e93336f3aeb9edd58778af3a398419b9f0b52f` |
| Acesso administrativo | Magisk e Termux com OpenSSH |
| Docker | Engine 29.10.0, cgroups v2, Alpine 3.22.8 e `fuse-overlayfs` |
| Rede | Bridge do Docker, iptables legacy e acesso remoto pelo Tailscale |

O nome **Evolution X 12.2** pode corresponder a várias builds. Use a data ou o identificador completo para escolher a fonte do kernel e os módulos.

O ZIP de **14/09/2026** foi baixado e usado na instalação de referência. O tamanho e o SHA-256 da cópia local coincidem com os dados da Evolution X. Na checagem de **30/11/2026**, o download estava indisponível no endereço oficial, que retornou **HTTP 404**. [Manifesto oficial da build de 14/09](https://github.com/Evolution-X/OTA/blob/163ab0cfa8043496b2b0b5e8c6bd07f4bafd5f19/builds/venus.json) · [Nome, SHA-256 e endereço original do ZIP](docs/rom.md#identificar-a-build-de-referência)

> [!IMPORTANT]
> O pacote pré-compilado é exclusivo da build de 14/09/2026. Para usar outra build disponível, valide a configuração e a compatibilidade do kernel e dos módulos, prepare as imagens a partir da ROM escolhida e teste o boot, o Wi-Fi e o Docker no aparelho. As outras builds ainda aguardam essa validação. [Adaptação para outra build](docs/rom.md#usar-uma-build-diferente)

## Etapas da instalação

1. [Confirmar a build e o root](#1-confirmar-a-build-e-o-root)
2. [Preparar o kernel para os contêineres](#2-preparar-o-kernel-para-os-contêineres)
3. [Iniciar o Docker no Android](#3-iniciar-o-docker-no-android)
4. [Subir a central de mídia](#4-subir-a-central-de-mídia)
5. [Acessar e configurar os serviços](#5-acessar-e-configurar-os-serviços)

## 1. Confirmar a build e o root

Com o ADB autorizado por USB, confira a ROM instalada, o kernel e o acesso administrativo.

```sh
adb shell getprop ro.product.device
adb shell getprop ro.build.version.release
adb shell getprop ro.evolution.build.version
adb shell getprop ro.vendor_dlkm.build.version.incremental
adb shell uname -r
adb shell su -c id
```

Na referência, o codinome é `venus`, o identificador completo do ZIP é `EvolutionX-17.0-20260914-venus-12.2-Official` e o comando `id` retorna `uid=0`. Se `ro.evolution.build.version` estiver vazio, confira também o valor `1789381682` na propriedade da partição `vendor_dlkm` e confirme o ZIP original da instalação. Se o Magisk solicitar autorização para o ADB, confirme diretamente no aparelho.

> [!IMPORTANT]
> Antes de mexer no kernel, guarde os dados do Android, o ZIP da ROM instalada e as imagens originais de boot e recuperação da mesma build. Uma combinação errada de kernel e módulos pode impedir o Android de iniciar.

Quem já tem a build de referência e root pode seguir para o kernel ou validar o Docker existente. Se a ROM ou o root ainda precisarem ser preparados, veja o [guia opcional](docs/rom.md).

## 2. Preparar o kernel para os contêineres

Para a **Evolution X de 14/09/2026** no Mi 11 `venus`, a [release do kernel pré-compilado](docs/kernel-precompilado.md) permite montar `boot.img`, `vendor_boot.img` e `vendor_dlkm.img` a partir do ZIP original da ROM, sem compilar. O procedimento abaixo é para quem vai compilar o próprio kernel.

Se o kernel disponibiliza `/proc/config.gz`, salve a configuração da própria ROM no computador.

```sh
adb exec-out su -c 'cat /proc/config.gz' > venus-original.config.gz
gzip -t venus-original.config.gz
```

Use as fontes e o Clang da build da ROM. No código-fonte do kernel, combine a configuração original com [o fragmento Docker](kernel/venus-docker.config). O fragmento contém as opções adicionais usadas nessa referência, incluindo namespaces de PID, IPC e usuário, cgroups e regras de bridge. A configuração original fornece os demais recursos do aparelho.

Execute o exemplo em um ambiente Linux, com a ferramenta de compilação ARM64 da ROM já configurada no `PATH`.

```bash
export ARCH=arm64 LLVM=1 LLVM_IAS=1 CROSS_COMPILE=aarch64-linux-gnu- TARGET_PRODUCT=venus
mkdir -p out
gzip -dc /caminho/venus-original.config.gz > out/original.config
scripts/kconfig/merge_config.sh -m -O out out/original.config /caminho/mi11-home-server/kernel/venus-docker.config
make O=out olddefconfig
make O=out -j"$(nproc)" Image modules
```

O kernel de referência preservou a revisão do código-fonte e o `kernelrelease` da ROM. Os módulos do ramdisk de `vendor_boot` e da partição `vendor_dlkm` foram recompilados para esse kernel.

Confira a configuração final com o `check-config.sh` do Moby. Antes de empacotar as imagens, compare o nome, o `vermagic`, as dependências e os símbolos dos módulos com os originais. Use as imagens da ROM como referência de layout. [Fontes do kernel de referência](https://github.com/Evolution-X-Devices/kernel_xiaomi_venus/tree/73e93336f3aeb9edd58778af3a398419b9f0b52f) · [Verificador do Moby](https://github.com/moby/moby/blob/master/contrib/check-config.sh)

Depois de iniciar o Android com o kernel correspondente, confirme o Wi-Fi, o armazenamento e o acesso por ADB antes de preparar o Docker.

## 3. Iniciar o Docker no Android

O [inicializador](docker/engine-launch.sh) espera a seguinte estrutura no armazenamento interno do Android.

| Caminho relativo a `/data/adb/mi11-docker/engine-29-probe` | Conteúdo |
|---|---|
| `alpine-root/` | Alpine minirootfs ARM64 descompactado, com `iptables`, `iproute2` e `ca-certificates` |
| `docker/` | Binários estáticos ARM64 do Docker e `fuse-overlayfs` executável |
| `docker/iptables`, `docker/ip6tables` | Links para `/usr/sbin/iptables-legacy` e `/usr/sbin/ip6tables-legacy` dentro do Alpine |
| `alpine-state/daemon.json` | [Configuração do daemon](docker/daemon.json) |
| `mi11-mount-helper`, `mi11-pivot-root` | Binários ARM64 para Android, compilados a partir dos arquivos-fonte do repositório |
| `engine-launch.sh` | Cópia do inicializador desta pasta |

Use downloads oficiais, verifique os checksums disponíveis e extraia o rootfs em uma pasta nova. Para compilar os auxiliares, adicione a pasta `bin` do compilador do Android NDK ao `PATH`. Execute os comandos na raiz deste projeto e copie os dois binários gerados para o diretório indicado na tabela.

```sh
aarch64-linux-android35-clang -O2 docker/mount-helper.c -o mi11-mount-helper
aarch64-linux-android35-clang -O2 docker/pivot-root.c -o mi11-pivot-root
```

Mantenha a pasta do daemon e o socket acessíveis somente ao administrador. [Alpine ARM64](https://dl-cdn.alpinelinux.org/alpine/v3.22/releases/aarch64/) · [Binários Docker](https://docs.docker.com/engine/install/binaries/) · [FUSE OverlayFS](https://github.com/containers/fuse-overlayfs) · [Android NDK](https://developer.android.com/ndk/downloads) · [Termux](https://github.com/termux/termux-app)

### Iniciar e testar o daemon

Inicie o script em um shell administrativo e mantenha a sessão aberta durante o teste.

```sh
adb shell su -c '/system/bin/sh /data/adb/mi11-docker/engine-29-probe/engine-launch.sh'
```

Em outro shell administrativo no Mi 11, valide a API e um contêiner simples.

```sh
engine=/data/adb/mi11-docker/engine-29-probe
export DOCKER_HOST="unix://$engine/alpine-state/docker.sock"
"$engine/docker/docker" info
"$engine/docker/docker" run --rm alpine:3.22 uname -m
"$engine/docker/docker" run --rm alpine:3.22 wget -qO /dev/null https://example.org/
```

### Diagnosticar a rede dos contêineres

Se o daemon funciona e o último teste falha, verifique o DNS e as rotas de ida e retorno da bridge. Na configuração de referência, uma regra encaminhou o tráfego de saída da bridge pela tabela do Wi-Fi. Outra encaminhou o tráfego de retorno pela tabela principal do Android.

Os nomes de interface e as sub-redes variam. Confira `ip -4 rule show`, `ip -4 route show table wlan0` e `docker network inspect bridge` no aparelho antes de reproduzir qualquer regra. Mantenha o daemon em primeiro plano até validar esse fluxo. Depois, é possível configurar a inicialização pelo mecanismo de scripts de boot do Magisk e conferir o acesso após reiniciar.

## 4. Subir a central de mídia

Use o cliente Docker e o Compose do Termux apontando para o socket acima. Se estiver em um shell administrativo do Android, exporte o caminho do Termux.

```sh
export PREFIX=/data/data/com.termux/files/usr
export PATH="$PREFIX/bin:$PATH"
export DOCKER_HOST=unix:///data/adb/mi11-docker/engine-29-probe/alpine-state/docker.sock
docker compose version
```

O exemplo usa `/srv/docker/media` no ambiente do daemon. No Android, essa pasta corresponde a `alpine-state/media`. Crie as pastas `config/<serviço>`, `data/torrents`, `data/media/movies` e `data/media/tv` nesse diretório. Dê ao UID/GID configurado no Compose acesso às pastas de download, mídia e configuração. Use um diretório novo para que a inicialização não altere permissões de uma biblioteca existente.

```sh
docker compose -f compose.yaml config --quiet
docker compose -f compose.yaml up -d
docker compose -f compose.yaml ps
```

## 5. Acessar e configurar os serviços

### Acesso pelo Tailscale

Os painéis do exemplo escutam no loopback do Mi 11. Com o SSH configurado no Termux e os dois aparelhos na mesma rede Tailscale, um túnel local dá acesso ao painel pelo computador.

```sh
ssh -N -L 8096:127.0.0.1:8096 -p 8022 USUARIO_TERMUX@IP_TAILSCALE_DO_MI11
```

Abra `http://127.0.0.1:8096` no computador. Para os outros painéis, adapte a porta local e remota conforme o [Compose](compose.yaml). Este acesso funciona sem redirecionar portas no roteador. [Tailscale para Android](https://tailscale.com/kb/1077/install-android)

### Configuração inicial dos painéis

| Serviço | Porta | Configuração |
|---|---:|---|
| qBittorrent | `8090` | Salve os downloads em `/data/torrents` e mude a senha inicial da interface. |
| Radarr e Sonarr | `7878` e `8989` | Use `qbittorrent:8090` como cliente de downloads. As pastas finais são `/data/media/movies` e `/data/media/tv`, respectivamente. As montagens mantêm o caminho do download igual nos três serviços. |
| Prowlarr | `9696` | Vincule o Radarr em `http://radarr:7878` e o Sonarr em `http://sonarr:8989`. Crie as credenciais e configure suas fontes pelo painel. |
| Bazarr | `6767` | Conecte o Radarr e o Sonarr. Se quiser legendas em português do Brasil, escolha esse idioma como padrão. |
| Jellyfin | `8096` | Cadastre as pastas de filmes e séries. |

### Reprodução com pouca carga no Mi 11

O Mi 11 teve dificuldade para reproduzir arquivos que exigiam transcodificação de vídeo em tempo real. Esse processo decodifica o vídeo e o codifica novamente no servidor. Para reduzir a carga no aparelho, a transcodificação de vídeo foi desativada no Jellyfin. [Transcodificação no Jellyfin](https://jellyfin.org/docs/general/post-install/transcoding/)

Com essa configuração, a TV ou o navegador precisa conseguir decodificar o vídeo original. No teste pelo navegador, o vídeo H.264 foi enviado sem conversão e o áudio foi convertido para AAC quando necessário. [Compatibilidade dos clientes Jellyfin](https://jellyfin.org/docs/general/clients/codec-support/)

O perfil de referência do Radarr aceitava filmes em 1080p ou 4K, de 1 a 10 GB, com H.264 indicado no título do release. O filtro depende das informações no título. Use `ffprobe` para conferir os codecs de vídeo e áudio do arquivo.

### Outras aplicações

O OpenBot foi instalado como exemplo de outra aplicação no Docker. A instalação e a configuração dependem dos requisitos de cada serviço.

## Validação no aparelho de referência

- Docker ARM64 com cgroups v2, bridge e armazenamento `fuse-overlayfs`.
- Serviços de mídia acessíveis por rede local e pelo Tailscale na configuração em uso.
- Importação do qBittorrent pelo Radarr, indexação no Jellyfin e legenda PT-BR pelo Bazarr.
- Reprodução no navegador com o vídeo original e conversão somente de áudio.

Para relatar um teste em outra build ou pedir ajuda com uma etapa, use o [modelo de contribuição](CONTRIBUTING.md). O [AGENTS.md](AGENTS.md) dá contexto para revisão com IA.
