# Monitor Datadog sur la dépense des agents

Les logs JSON écrits par `suivi.journaliser()` arrivent dans Datadog avec l'attribut `cout_usd`.

1. Créez une facette de mesure sur `@cout_usd` (Logs > Configuration, ou depuis un log).
2. Créez un monitor de type **Logs**, ou en mode requête :

```
logs("service:agent-astreinte").index("*").rollup("sum", "@cout_usd").last("1d") > 20
```

L'alerte se déclenche quand l'agent a dépensé plus de 20 $ sur les dernières 24 h.
Adaptez le `service` à celui de votre application.
