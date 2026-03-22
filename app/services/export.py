import xlsxwriter

def export_to_excel(word_stats: dict, total_lines: int, result_path: str):
    """
    Экспорт статистики в xlsx построчно.
    """
    workbook = xlsxwriter.Workbook(result_path, {'constant_memory': True})
    worksheet = workbook.add_worksheet("Report")
    
    worksheet.write_row(0, 0, ["Словоформа", "Общее количество", "Вхождения по строкам"])
    
    row_idx = 1
    for word, stats in word_stats.items():
        total_count = stats['total']
        lines_dict = stats['lines']
        
        occurrences = [str(lines_dict.get(i, 0)) for i in range(total_lines)]
        occurrences_str = ",".join(occurrences)
        
        if len(occurrences_str) > 32700:
            occurrences_str = occurrences_str[:32700] + "... (truncated)"
            
        worksheet.write_row(row_idx, 0, [word, total_count, occurrences_str])
        row_idx += 1
        
    workbook.close()
