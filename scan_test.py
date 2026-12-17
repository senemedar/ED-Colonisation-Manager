from scanner import scan

def show_progress(current, total, filename):

    print(
        f"{current}/{total}: {filename}"
    )

scan(show_progress)