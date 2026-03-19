#!/bin/bash
# ══════════════════════════════════════════════════════════════
#  Script para gerar o executável do Extrator de Contexto
# ══════════════════════════════════════════════════════════════

echo "🚀 Gerando executável..."

pyinstaller \
    --onedir \
    --windowed \
    --name "Extrator de Contexto" \
    --clean \
    main.py

echo ""
echo "✅ Pronto! O executável está em:"
echo "   dist/Extrator de Contexto.app"
echo ""
echo "Para distribuir para outra pessoa, compacte o .app:"
echo "   cd dist && zip -r 'Extrator de Contexto.zip' 'Extrator de Contexto.app'"
echo ""
echo "A pessoa só precisa descompactar e dar duplo clique no .app!"

