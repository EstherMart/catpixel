# catpixel – Compactador de imagens BMP

Compactador/descompactador de imagens bitmap em formato próprio (`.cpx`).

## Técnicas

Pipeline por pixel: predição → resíduo → quantização → zigzag → Golomb-Rice.

| Etapa | Tipo | Arquivo |
|---|---|---|
| Predição DPCM (média dos vizinhos, laço fechado) | decorrelação | `compactador/tecnicas/predicao.py` |
| Quantização (passo `2·delta+1`) | com perdas (só se `delta > 0`) | `compactador/tecnicas/quantizacao.py` |
| Codificação Golomb-Rice | sem perdas | `compactador/tecnicas/golomb_rice.py` |

Com `--delta 0` (padrão) todo o processo é sem perdas.

## Estrutura

```
main.py                    # CLI
imagens/benchmark.bmp
compactador/
├── codec.py               # formato .cpx: compactar / descompactar
├── tecnicas/              # algoritmos de compressão
└── io_utils/              # BitWriter/BitReader e leitura/escrita de BMP
```

## Uso

```
pip install -r requirements.txt
python main.py compactar imagens/benchmark.bmp saida/img.cpx --delta 0
python main.py descompactar saida/img.cpx saida/img.bmp
python main.py testar imagens/benchmark.bmp --delta 3
```

## Resultados no benchmark (852.602 bytes) 

| delta | Bytes | Razão | Erro máx. | PSNR |
|---|---|---|---|---|
| 0 (sem perdas) | 575.613 | 1,48:1 | 0 | ∞ |
| 1  | 412.442 | 2,07:1 | 1  | 50,0 dB |
| 2  | 332.283 | 2,57:1 | 2  | 45,4 dB |
| 3  | 287.670 | 2,96:1 | 3  | 42,5 dB |
| 5  | 216.122 | 3,95:1 | 5  | 38,2 dB |
| 8  | 172.605 | 4,94:1 | 8  | 34,6 dB |
| 12 | 148.041 | 5,76:1 | 12 | 32,4 dB |
