# Contributing to SENTRIX Platform

Obrigado por considerar contribuir para o SENTRIX Platform! 🎉

## Como Contribuir

### 🐛 Reportando Bugs

Ao abrir uma issue, por favor inclua:

- **Descrição clara** do problema
- **Passos para reproduzir** o erro
- **Comportamento esperado** vs **comportamento atual**
- **Screenshots** (se aplicável)
- **Ambiente** (OS, Python version, etc)

### 💡 Sugerindo Enhancements

Sugestões são sempre bem-vindas! Para sugerir uma melhoria:

1. Descreva a funcionalidade desejada
2. Explique por que seria útil
3. Liste alguns exemplos de como seria utilizada

### 🔧 Submitting Pull Requests

1. Fork o repositório
2. Crie uma branch para sua feature:
   ```bash
   git checkout -b feature/AmazingFeature
   ```

3. Faça suas mudanças e commit:
   ```bash
   git commit -m 'Add some AmazingFeature'
   ```

4. Push para a branch:
   ```bash
   git push origin feature/AmazingFeature
   ```

5. Abra um Pull Request com uma descrição clara das mudanças

## 📋 Guidelines

### Code Style
- Siga PEP 8
- Use type hints quando possível
- Documente suas funções com docstrings

### Commits
- Use mensagens claras e descritivas
- Use emojis para categorizar commits:
  - 🎉 Nova feature
  - 🐛 Bug fix
  - 📝 Documentação
  - ♻️ Refactoring
  - ✅ Testes
  - 🚀 Deploy

### Testing
- Adicione testes para novas features
- Certifique-se que todos os testes passam
- Mantenha cobertura de testes acima de 80%

### Documentation
- Atualize documentação relevante
- Adicione exemplos quando apropriado
- Mantenha README atualizado

## 📚 Development Setup

```bash
# Clone e setup
git clone https://github.com/Lucas-dev98/sentrix.git
cd sentrix
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt

# Run tests
pytest

# Format code
black backend src
flake8 backend src

# Run linters
mypy backend src
```

## 🎯 Roadmap

Veja [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) para o roadmap completo.

## ❓ Questions?

Abra uma issue com o label `question` ou entre em contato via email.

## 📜 License

Ao contribuir, você concorda que suas contribuições serão licenciadas sob a MIT License.

---

**Obrigado por contribuir! 🙏**
