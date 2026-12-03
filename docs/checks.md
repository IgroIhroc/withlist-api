# GitHub Actions — перевірка захисту main

Активний ruleset вимагає pull request, актуальну відносно `main` гілку і зелені перевірки `API lint (Ruff)` та `API tests (pytest)`. Застарілі схвалення скидаються після нових комітів. Force-push і видалення `main` заборонені. Список винятків порожній. Для індивідуальної роботи мінімальна кількість схвалень дорівнює нулю. [Ruleset](https://github.com/IgroIhroc/withlist-api/rules/28691136)

## Блокування злиття

1. У демонстраційному PR не проходить обов’язкова перевірка. GitHub показує `Required checks failing`, а `Merge pull request` заблокована. [Pull request #2](https://github.com/IgroIhroc/withlist-api/pull/2)

   ![Обов’язкова перевірка API червона, кнопка злиття заблокована](assets/blocked.jpg)

2. Ruff показав помилку `F401` у `tests/ci_probe.py:1:8` через невикористаний імпорт `math`. [Журнал Ruff](https://github.com/IgroIhroc/withlist-api/actions/runs/47191929702/job/144559481029#step:3:12)

   ![Рядок F401 у журналі GitHub Actions](assets/error.jpg)

3. Після видалення невикористаного імпорту обов’язкові перевірки пройшли і `Merge pull request` стала активною в тому самому PR.

   ![Той самий PR після виправлення, кнопка злиття активна](assets/passed.jpg)

## Вимірювання кешу

Дві спроби одного прогону на тому самому коміті. Час узято з поля `Total duration` на сторінках GitHub Actions.

| Прогін | Час |
| --- | --- |
| [Без кешу](https://github.com/IgroIhroc/withlist-api/actions/runs/47190990799/attempts/1) | 53 с |
| [З кешем](https://github.com/IgroIhroc/withlist-api/actions/runs/47190990799/attempts/2) | 47 с |

Найдовший крок — `Initialize containers` у `API tests (pytest)`, 12 с без кешу і 10 с з кешем.

У першій спробі GitHub Actions завантажив wheel-пакети й зберіг їх у кеш. У другій спробі кеш відновився, крок `Download dependency wheels` пропущено, а встановлення виконано з локальних wheel-пакетів через `--no-index`. [Перший журнал](https://github.com/IgroIhroc/withlist-api/actions/runs/47190990799/job/144556300305), [повторний журнал](https://github.com/IgroIhroc/withlist-api/actions/runs/47190990799/job/144557493546)
