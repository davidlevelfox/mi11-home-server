# Reprodução e diagnóstico

Este guia começa com a **Evolution X 12.2**, build de **14/09/2026**, já instalada no **Mi 11 M2011K2G (`venus`)** e com root disponível. Consulte a [preparação opcional da ROM e do Magisk](rom.md) se precisar chegar a essa base. Confirme cada etapa antes de passar à próxima para separar falhas no kernel, no Docker e na rede.

## 1. Identificar a build e preparar o kernel

Registre a saída destes comandos no computador com o ADB autorizado.

```sh
adb shell getprop ro.product.device
adb shell getprop ro.evolution.build.version
adb shell getprop ro.build.ab_update
adb shell getprop ro.boot.slot_suffix
adb shell uname -r
adb shell su -c id
```

Guarde a ROM, as imagens originais da mesma build e um backup dos dados. O aparelho de referência usa slots A/B. Confirme o slot e a compatibilidade das imagens com o guia da sua ROM antes de autorizar qualquer gravação. [Evolution X para o Mi 11](https://evolution-x.org/device/venus)

### Configuração, kernel e módulos

1. Use a configuração original e as fontes correspondentes à build da ROM. [Revisão de referência do kernel](https://github.com/Evolution-X-Devices/kernel_xiaomi_venus/tree/73e93336f3aeb9edd58778af3a398419b9f0b52f)
2. Na build de referência, use o Clang Android **r563880c** e a configuração final, que inclui as opções do fragmento para Docker. Compile `Image` e os módulos. O `kernelrelease` esperado é `5.4.302-qgki-g73e93336f3ae`. [Fragmento de configuração para Docker](../kernel/venus-docker.config)
3. Use o layout das imagens originais para empacotar o kernel em `boot`. Preserve o DTB e inclua os módulos recompilados no ramdisk de `vendor_boot`. Prepare `vendor_dlkm` com os módulos, as dependências e os metadados correspondentes. [Ferramentas de boot do Android](https://android.googlesource.com/platform/system/tools/mkbootimg/)
4. Confira o `vermagic`, as dependências, os aliases e os símbolos dos módulos. Compare o layout das imagens e o tamanho das partições antes de gravar. Aplique o Magisk à imagem de boot correspondente para manter o root. [Instalação do Magisk](https://topjohnwu.github.io/Magisk/install.html)

Para comparar o seu resultado com a compilação de referência, use a [configuração original da ROM](../kernel/venus-20260914-original.config) e a [configuração final com suporte ao Docker](../kernel/venus-20260914-docker.config). O [extrator de imagens](rom.md#extrair-as-imagens-da-build-de-referência) prepara as imagens originais a partir do ZIP correspondente.

Para a build exata de 14/09/2026, o [pacote pré-compilado](kernel-precompilado.md) monta as imagens no computador a partir do ZIP original da ROM. Para outras builds, valide a configuração, os módulos e o empacotamento correspondentes no próprio aparelho antes de preparar o Docker.

### Compilar a revisão usada na release

No Linux, extraia o arquivo de fontes da release. Coloque o Clang Android `r563880c` (build `14054515`) e a ferramenta cruzada `aarch64-linux-gnu-` no `PATH`. Prepare também Clang 21 e o linker para compilar as ferramentas do host. Execute na raiz das fontes do kernel, com o caminho da configuração final do projeto.

```bash
mkdir -p out
cp /caminho/mi11-home-server/kernel/venus-20260914-docker.config out/.config
printf '%s\n' '-g73e93336f3ae' > .scmversion

args=(
  ARCH=arm64 O=out LLVM=1 LLVM_IAS=1 CROSS_COMPILE=aarch64-linux-gnu-
  TARGET_PRODUCT=venus HOSTCC=/usr/bin/clang-21 HOSTCXX=/usr/bin/clang++-21
  HOSTLD=/usr/bin/ld KBUILD_BUILD_USER=build-user KBUILD_BUILD_HOST=build-host
  KBUILD_BUILD_VERSION=1 "KBUILD_BUILD_TIMESTAMP=Mon Sep 14 13:46:54 UTC 2026"
)
make "${args[@]}" olddefconfig
make "${args[@]}" -j"$(nproc)" Image modules
make "${args[@]}" INSTALL_MOD_PATH="$PWD/out/modules" INSTALL_MOD_STRIP=1 modules_install
make -s "${args[@]}" kernelrelease
```

O resultado inclui `out/arch/arm64/boot/Image` e os módulos em `out/modules/lib/modules/5.4.302-qgki-g73e93336f3ae`. Use as fontes, a configuração e os módulos da mesma revisão. A montagem das imagens com o pacote da release foi conferida byte a byte. Recompilar a partir das fontes é um procedimento separado, e o hash pode variar com o ambiente de compilação.

### Critério para avançar

Confirme que o Android inicia com Wi-Fi, armazenamento e ADB operacionais. Verifique se a configuração final do kernel atende aos requisitos de namespaces, cgroups, bridge e iptables para rodar o Docker. [check-config.sh do Moby na revisão de referência](https://github.com/moby/moby/blob/01573380f945924cd2b4d99330fb233bc5117bb8/contrib/check-config.sh)

## 2. Montar o ambiente Alpine e Docker

Organize os arquivos no armazenamento interno do Android conforme as instruções do README. [Instalação do Docker](../README.md#3-iniciar-o-docker-no-android)

```text
/data/adb/mi11-docker/engine-29-probe/
├── alpine-root/
├── alpine-state/
│   └── daemon.json
├── docker/
├── engine-launch.sh
├── mi11-mount-helper
└── mi11-pivot-root
```

O cliente acessa o socket em `alpine-state/docker.sock` no Android. Para o daemon, `alpine-state/` está montado como `/srv/docker` dentro do Alpine. Ao definir uma montagem de diretório para um contêiner, use o caminho que o daemon enxerga.

### Diagnóstico por sintoma

| Sintoma | O que conferir |
|---|---|
| Android fica no logo ou perde Wi-Fi | Correspondência entre a ROM, o kernel e os módulos do ramdisk e de `vendor_dlkm`. Faça a recuperação com os arquivos da build que você guardou. |
| Docker não inicia | Log do daemon em primeiro plano, configuração final do kernel, caminhos do rootfs e execução de `fuse-overlayfs --version` dentro do ambiente Linux. |
| Docker inicia e o contêiner fica sem internet | Interface e tabela usadas pelo Wi-Fi, sub-rede da bridge, regras IPv4 de ida e retorno e resolução DNS. |
| O cliente não encontra o daemon | Socket local em `alpine-state/docker.sock`, valor de `DOCKER_HOST` e permissões do shell. |
| A montagem de diretório aparece vazia | Caminho de origem no ambiente Alpine do daemon e permissões de acesso. |

No shell root do Android, estes comandos ajudam a localizar uma falha de saída da bridge.

```sh
engine=/data/adb/mi11-docker/engine-29-probe
export DOCKER_HOST="unix://$engine/alpine-state/docker.sock"
"$engine/docker/docker" info --format 'armazenamento={{.Driver}} cgroups={{.CgroupVersion}} arquitetura={{.Architecture}}'
"$engine/docker/docker" network inspect bridge --format '{{range .IPAM.Config}}{{.Subnet}} {{.Gateway}}{{end}}'
ip -4 rule show
ip -4 route show table all
"$engine/docker/docker" run --rm alpine:3.22 nslookup example.org
"$engine/docker/docker" run --rm alpine:3.22 wget -qO /dev/null https://example.org/
```

Na configuração de referência, o tráfego da bridge sai pela tabela do Wi-Fi. O tráfego de retorno usa a tabela principal do Android. Se o contêiner estiver sem saída, confira a interface, a tabela do Wi-Fi e a sub-rede da bridge do aparelho antes de ajustar as regras.

Se uma etapa divergir, envie um [relato de teste](../CONTRIBUTING.md) com a versão usada e a primeira falha observada.
