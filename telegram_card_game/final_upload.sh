#!/bin/bash

# 🚀 Финальная загрузка Telegram Card Game на GitHub
# Автор: AI Assistant

echo "🎮 Финальная загрузка на GitHub"
echo "================================"

# Проверяем статус
echo "📋 Текущий статус Git:"
git status

echo ""
echo "🔗 Настройки удаленного репозитория:"
git remote -v

echo ""
echo "📊 Статистика проекта:"
echo "- $(find . -name "*.py" | wc -l) Python файлов"
echo "- $(find . -name "*.md" | wc -l) файлов документации"
echo "- $(git log --oneline | wc -l) коммитов"
echo "- $(git ls-files | wc -l) файлов в репозитории"

echo ""
echo "🚀 Для завершения загрузки выполните:"
echo ""
echo "1. Убедитесь, что репозиторий создан на GitHub:"
echo "   https://github.com/sxntce/telegram-card-game"
echo ""
echo "2. Выполните команду загрузки:"
echo "   git push -u origin main"
echo ""
echo "3. При запросе авторизации используйте:"
echo "   - Username: sxntce"
echo "   - Password: ваш GitHub токен (не пароль!)"
echo ""
echo "4. Для создания токена:"
echo "   https://github.com/settings/tokens"
echo "   (нужны права 'repo')"
echo ""

# Открываем страницы GitHub
echo "🌐 Открываем необходимые страницы GitHub..."
open "https://github.com/sxntce/telegram-card-game" 2>/dev/null || echo "Откройте: https://github.com/sxntce/telegram-card-game"
open "https://github.com/settings/tokens" 2>/dev/null || echo "Откройте: https://github.com/settings/tokens"

echo ""
echo "✅ Готово! После выполнения команды git push ваш проект будет на GitHub"
echo "🎉 URL: https://github.com/sxntce/telegram-card-game"
