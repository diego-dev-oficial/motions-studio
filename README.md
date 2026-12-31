# Motions Studio

Skill única de motion design do chefe — **só para vídeo**: vídeo vertical,
narração, legenda, corte, ffmpeg e tribunal, num arquivo só. Funciona no
Claude Code e no chat normal, no celular e no desktop.

## Estrutura

```
motions-studio/
├── README.md
└── motion-design-chefe/
    ├── SKILL.md                 <- a skill inteira, um arquivo só
    ├── references/
    │   ├── REFERENCIAS.md       <- índice das referências
    │   ├── google-voce-vive-dentro-dele-1.mp4
    │   └── google-voce-vive-dentro-dele-2.mp4
    └── scripts/
        └── qa_video.py          <- QA medido: probe + congelado + loudness
```

## Como usar

**Claude Code:** copia a pasta `motion-design-chefe/` pra
`.claude/skills/` do teu projeto (ou `~/.claude/skills/` pra valer em
todos). Invoca com `/motion-design-chefe`. As referências ficam em
`references/` pra assistir antes de desenhar; o QA roda com
`python3 scripts/qa_video.py arquivo.mp4`.

**Chat normal:** cola ou anexa o `SKILL.md` inteiro no começo da conversa
e manda o vídeo de referência junto. Sem terminal, o agente entrega
roteiro, storyboard e código, e declara o que não conseguiu medir.
