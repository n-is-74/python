#!/usr/bin/env python3
"""
Простое приложение для управления задачами через командную строку
"""

import click
from colorama import init, Fore, Style
from task_manager import TaskManager
from datetime import datetime

# Инициализация colorama для цветного вывода
init()

# Создание экземпляра менеджера задач
tm = TaskManager()


def format_datetime(iso_string: str) -> str:
    """Форматирует ISO строку в читаемый формат"""
    if not iso_string:
        return "—"
    dt = datetime.fromisoformat(iso_string)
    return dt.strftime("%d.%m.%Y %H:%M")


@click.group()
def cli():
    """Task Manager - простое приложение для управления задачами"""
    pass


@cli.command()
@click.argument('title')
@click.option('--description', '-d', default="", help='Описание задачи')
def add(title: str, description: str):
    """Добавить новую задачу"""
    task_id = tm.add_task(title, description)
    click.echo(f"{Fore.GREEN}✓ Задача #{task_id} добавлена: {title}{Style.RESET_ALL}")


@cli.command()
def list():
    """Показать все задачи"""
    tasks = tm.get_tasks()
    
    if not tasks:
        click.echo(f"{Fore.YELLOW}📝 Задач пока нет{Style.RESET_ALL}")
        return
    
    click.echo(f"\n{Fore.CYAN}📋 Список задач:{Style.RESET_ALL}")
    click.echo("─" * 80)
    
    for task in tasks:
        status = "✅" if task['completed'] else "⏳"
        color = Fore.GREEN if task['completed'] else Fore.WHITE
        
        click.echo(f"{color}{status} #{task['id']} {task['title']}{Style.RESET_ALL}")
        
        if task['description']:
            click.echo(f"   📝 {task['description']}")
        
        click.echo(f"   📅 Создано: {format_datetime(task['created_at'])}")
        
        if task['completed_at']:
            click.echo(f"   ✅ Завершено: {format_datetime(task['completed_at'])}")
        
        click.echo()


@cli.command()
@click.option('--active-only', '-a', is_flag=True, help='Показать только активные задачи')
def pending(active_only: bool):
    """Показать незавершенные задачи"""
    tasks = tm.get_tasks(show_completed=not active_only)
    pending_tasks = [task for task in tasks if not task['completed']]
    
    if not pending_tasks:
        click.echo(f"{Fore.GREEN}🎉 Все задачи выполнены!{Style.RESET_ALL}")
        return
    
    click.echo(f"\n{Fore.YELLOW}⏳ Активные задачи ({len(pending_tasks)}):{Style.RESET_ALL}")
    click.echo("─" * 80)
    
    for task in pending_tasks:
        click.echo(f"⏳ #{task['id']} {task['title']}")
        if task['description']:
            click.echo(f"   📝 {task['description']}")
        click.echo(f"   📅 {format_datetime(task['created_at'])}")
        click.echo()


@cli.command()
@click.argument('task_id', type=int)
def complete(task_id: int):
    """Отметить задачу как выполненную"""
    task = tm.get_task(task_id)
    if not task:
        click.echo(f"{Fore.RED}❌ Задача #{task_id} не найдена{Style.RESET_ALL}")
        return
    
    if task['completed']:
        click.echo(f"{Fore.YELLOW}ℹ️  Задача #{task_id} уже выполнена{Style.RESET_ALL}")
        return
    
    if tm.complete_task(task_id):
        click.echo(f"{Fore.GREEN}✅ Задача #{task_id} отмечена как выполненная!{Style.RESET_ALL}")
    else:
        click.echo(f"{Fore.RED}❌ Ошибка при обновлении задачи{Style.RESET_ALL}")


@cli.command()
@click.argument('task_id', type=int)
@click.confirmation_option(prompt='Вы уверены, что хотите удалить эту задачу?')
def delete(task_id: int):
    """Удалить задачу"""
    task = tm.get_task(task_id)
    if not task:
        click.echo(f"{Fore.RED}❌ Задача #{task_id} не найдена{Style.RESET_ALL}")
        return
    
    if tm.delete_task(task_id):
        click.echo(f"{Fore.GREEN}🗑️  Задача #{task_id} удалена{Style.RESET_ALL}")
    else:
        click.echo(f"{Fore.RED}❌ Ошибка при удалении задачи{Style.RESET_ALL}")


@cli.command()
@click.argument('task_id', type=int)
def show(task_id: int):
    """Показать детали задачи"""
    task = tm.get_task(task_id)
    if not task:
        click.echo(f"{Fore.RED}❌ Задача #{task_id} не найдена{Style.RESET_ALL}")
        return
    
    status = "✅ Выполнена" if task['completed'] else "⏳ В процессе"
    color = Fore.GREEN if task['completed'] else Fore.YELLOW
    
    click.echo(f"\n{Fore.CYAN}📋 Задача #{task['id']}{Style.RESET_ALL}")
    click.echo("─" * 50)
    click.echo(f"📝 Название: {task['title']}")
    
    if task['description']:
        click.echo(f"📄 Описание: {task['description']}")
    
    click.echo(f"{color}🏷️  Статус: {status}{Style.RESET_ALL}")
    click.echo(f"📅 Создано: {format_datetime(task['created_at'])}")
    
    if task['completed_at']:
        click.echo(f"✅ Завершено: {format_datetime(task['completed_at'])}")
    
    click.echo()


@cli.command()
def stats():
    """Показать статистику задач"""
    tasks = tm.get_tasks()
    
    if not tasks:
        click.echo(f"{Fore.YELLOW}📊 Статистика пуста - задач пока нет{Style.RESET_ALL}")
        return
    
    total = len(tasks)
    completed = len([t for t in tasks if t['completed']])
    pending = total - completed
    completion_rate = (completed / total * 100) if total > 0 else 0
    
    click.echo(f"\n{Fore.CYAN}📊 Статистика задач:{Style.RESET_ALL}")
    click.echo("─" * 30)
    click.echo(f"📝 Всего задач: {total}")
    click.echo(f"{Fore.GREEN}✅ Выполнено: {completed}{Style.RESET_ALL}")
    click.echo(f"{Fore.YELLOW}⏳ В процессе: {pending}{Style.RESET_ALL}")
    click.echo(f"📈 Процент выполнения: {completion_rate:.1f}%")
    click.echo()


if __name__ == '__main__':
    cli()