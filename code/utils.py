# turns ``rows'' (a list of rows, each a list of cells as strings, header rows first) into an aligned table:
# every column as wide as its longest cell, filled with spaces, and a dashes line under the header rows
# <header_rows>  how many of the first rows are column titles (1 if not given)
def format_table(rows, header_rows=1):
    # ``widths'' list: width of each column = its longest cell
    widths = []
    for column in range(len(rows[0])):
        longest = 0
        for row in rows:
            longest = max(longest, len(row[column]))
        widths.append(longest)

    lines = []
    for row in rows:
        padded = []
        for column in range(len(row)):
            padded.append(row[column].ljust(widths[column]))    # ljust: fills with spaces on the right
        lines.append("| " + " | ".join(padded) + " |")
        if len(lines) == header_rows:     # dashes line under the header rows
            lines.append("|" + "|".join("-" * (width + 2) for width in widths) + "|")

    return "\n".join(lines)
