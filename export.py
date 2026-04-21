import pandas as pd
from database import get_today
from datetime import datetime
from io import BytesIO

def export_excel():

    date = str(datetime.now().date())
    data = get_today(date)

    df = pd.DataFrame(
        data,
        columns=["SID", "Name", "Date", "IN Time", "OUT Time"]
    )

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)

    return output.getvalue()