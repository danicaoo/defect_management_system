from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from io import BytesIO
from flask import send_file
from datetime import datetime

def generate_defects_report(defects, format='excel'):
    """Генерация отчета дефектов без pandas"""
    
    if format == 'excel':
        return generate_excel_report(defects)
    elif format == 'csv':
        return generate_csv_report(defects)
    else:
        return "Формат не поддерживается"

def generate_excel_report(defects):
    """Генерация Excel отчета с использованием openpyxl"""
    wb = Workbook()
    ws = wb.active
    ws.title = "Дефекты"
    
    # Стили
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                   top=Side(style='thin'), bottom=Side(style='thin'))
    
    # Заголовки
    headers = ['ID', 'Заголовок', 'Описание', 'Статус', 'Приоритет', 'Проект', 'Создатель', 'Исполнитель', 'Срок', 'Дата создания']
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = border
    
    # Данные
    for row, defect in enumerate(defects, 2):
        ws.cell(row=row, column=1, value=defect.id).border = border
        ws.cell(row=row, column=2, value=defect.title).border = border
        ws.cell(row=row, column=3, value=defect.description[:100] + '...' if defect.description and len(defect.description) > 100 else (defect.description or '')).border = border
        ws.cell(row=row, column=4, value=defect.status).border = border
        ws.cell(row=row, column=5, value=defect.priority).border = border
        ws.cell(row=row, column=6, value=defect.project.name if defect.project else '').border = border
        ws.cell(row=row, column=7, value=defect.creator.get_full_name() if defect.creator else '').border = border
        ws.cell(row=row, column=8, value=defect.assignee.get_full_name() if defect.assignee else 'Не назначен').border = border
        ws.cell(row=row, column=9, value=defect.due_date.strftime('%d.%m.%Y') if defect.due_date else '').border = border
        ws.cell(row=row, column=10, value=defect.created_at.strftime('%d.%m.%Y %H:%M')).border = border
    
    # Автоматическая ширина колонок
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min((max_length + 2), 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Создаем лист со статистикой
    ws_stats = wb.create_sheet(title="Статистика")
    
    # Статистика по статусам
    status_counts = {}
    for defect in defects:
        status_counts[defect.status] = status_counts.get(defect.status, 0) + 1
    
    ws_stats['A1'] = 'Статистика по статусам'
    ws_stats['A1'].font = Font(bold=True, size=14)
    
    ws_stats['A3'] = 'Статус'
    ws_stats['B3'] = 'Количество'
    ws_stats['A3'].font = ws_stats['B3'].font = Font(bold=True)
    
    for i, (status, count) in enumerate(status_counts.items(), 4):
        ws_stats[f'A{i}'] = status
        ws_stats[f'B{i}'] = count
    
    # Сохранение в BytesIO
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    filename = f'defects_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    return send_file(buffer, download_name=filename, as_attachment=True)

def generate_csv_report(defects):
    """Генерация CSV отчета"""
    import csv
    from io import StringIO
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Заголовки
    writer.writerow(['ID', 'Заголовок', 'Описание', 'Статус', 'Приоритет', 'Проект', 'Создатель', 'Исполнитель', 'Срок', 'Дата создания'])
    
    # Данные
    for defect in defects:
        writer.writerow([
            defect.id,
            defect.title,
            defect.description[:100] + '...' if defect.description and len(defect.description) > 100 else (defect.description or ''),
            defect.status,
            defect.priority,
            defect.project.name if defect.project else '',
            defect.creator.get_full_name() if defect.creator else '',
            defect.assignee.get_full_name() if defect.assignee else 'Не назначен',
            defect.due_date.strftime('%d.%m.%Y') if defect.due_date else '',
            defect.created_at.strftime('%d.%m.%Y %H:%M')
        ])
    
    output.seek(0)
    buffer = BytesIO()
    buffer.write(output.getvalue().encode('utf-8-sig'))
    buffer.seek(0)
    
    filename = f'defects_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    return send_file(buffer, download_name=filename, as_attachment=True, mimetype='text/csv')

# Для совместимости с существующим кодом
def generate_defects_report_old(format='excel', filters=None):
    """Старая версия для совместимости"""
    from models.defect import Defect
    
    # Build query
    query = Defect.query
    
    if filters:
        if filters.get('project_id') and filters['project_id'] != 'all':
            query = query.filter(Defect.project_id == filters['project_id'])
        if filters.get('status') and filters['status'] != 'all':
            query = query.filter(Defect.status == filters['status'])
        if filters.get('priority') and filters['priority'] != 'all':
            query = query.filter(Defect.priority == filters['priority'])
        if filters.get('start_date'):
            try:
                start_date = datetime.strptime(filters['start_date'], '%Y-%m-%d')
                query = query.filter(Defect.created_at >= start_date)
            except ValueError:
                pass
        if filters.get('end_date'):
            try:
                end_date = datetime.strptime(filters['end_date'], '%Y-%m-%d')
                query = query.filter(Defect.created_at <= end_date)
            except ValueError:
                pass
    
    defects = query.all()
    
    return generate_defects_report(defects, format)
