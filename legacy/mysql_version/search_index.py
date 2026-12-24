"""Original MySQL search, kept for reference."""
import mysql.connector
from rich.console import Console
from rich.table import Table


def highlight_text(text, query):
    """Stand-in for the original helper, which was not kept. Returns text unchanged."""
    return text


def search_word_in_directory(connection, target_word):
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT * FROM all_files
        """)
        result = cursor.fetchall()
        if result:
            console = Console()
            table = Table(title="Search Results")
            table.add_column("#", justify="center")
            table.add_column("File Name", justify="left", style="cyan")
            table.add_column("Full Path", justify="left")
            table.add_column("File Type", justify="left", style="magenta")
            table.add_column("File Size", justify="right", style="green")
            table.add_column("Last Modified", justify="center", style="yellow")
            table.add_column("Word Count in HTML", justify="right", style="blue")
            file_count = 0
            for row in result:
                file_name = row[1]
                word_count = 0
                if row[3] == '.html':
                    text_content = row[6]
                    word_count = text_content.lower().count(target_word.lower())
                if target_word.lower() in file_name.lower() or word_count > 0:
                    file_count += 1
                    highlighted_file_name = highlight_text(file_name, target_word)
                    table.add_row(
                        str(file_count),
                        highlighted_file_name,
                        row[2],
                        row[3],
                        f"{row[4]:,}",
                        row[5].strftime("%Y-%m-%d %H:%M:%S"),
                        str(word_count)
                    )

            # Print the table
            console.print(table)
            console.print(f"Total {file_count} files found.")

        else:
            print("No files found with the specified name.")
    except mysql.connector.Error as error:
        print("Error searching files:", error)
