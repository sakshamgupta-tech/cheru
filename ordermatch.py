import re
from io import BytesIO

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Orderbook vs Summary - Smart Matcher", layout="wide")

st.markdown(
    """
<style>
    section[data-testid="stSidebar"] {display: none !important;}
    .main .block-container {padding: 2rem !important; max-width: 100% !important;}
    .stApp {margin-left: 0 !important;}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div style="position:fixed; top:10px; left:15px; z-index:999999; background:rgba(15,23,42,0.95);
            padding:0.8rem 1.4rem; border-radius:12px; border:1px solid #334155; backdrop-filter:blur(10px);">
    <b style="color:#00D4FF; font-size:1.4rem;">Recon Suite</b>
</div>
""",
    unsafe_allow_html=True,
)

col_back, col_space = st.columns([1, 5])
with col_back:
    if st.button("<- Dashboard", key="back_to_home"):
        st.switch_page("streamlit_app.py")

st.title("Orderbook vs Summary Reconciliation")
st.markdown(
    """
Upload Orderbook, Summary, optional Save MTM, and optional Algo UI Orderbook files. You can reconcile them and download the processed report.
The analysis preview shows `UserID` level sell value, buy value, PnL, allocation, and algo.
"""
)


def extract_server_code(filename: str) -> str:
    name = filename.upper()
    name = re.sub(r"\s*(ORDERBOOK|SUMMARY|SAVE\s*MTM|SAVEMTM|MTM|DB|\(\d+\))", "", name)
    name = re.sub(r"\.CSV|\.XLSX?|\.XLS", "", name)
    name = name.strip()

    match = re.search(r"VS\s*\d+", name)
    if match:
        return match.group(0).replace(" ", "")

    for word in name.split():
        if word.startswith("VS") and any(char.isdigit() for char in word):
            return word.replace(" ", "")

    return "UNKNOWN"


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    cols = df.columns.tolist()
    if len(cols) > 1:
        cols = cols[1:] + ["last"]
    df.columns = cols
    return df


def normalize_col_name(value) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value).strip().lower())


def normalize_user_id(value) -> str:
    if pd.isna(value):
        return ""
    text = str(value).strip()
    if text.endswith(".0"):
        text = text[:-2]
    return text.upper()


def to_number_series(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.replace(",", "", regex=False).str.strip()
    cleaned = cleaned.replace({"": None, "NAN": None, "None": None, "none": None})
    return pd.to_numeric(cleaned, errors="coerce")


def find_column(df: pd.DataFrame, candidates, contains=None):
    normalized = {normalize_col_name(col): col for col in df.columns}
    for candidate in candidates:
        found = normalized.get(normalize_col_name(candidate))
        if found is not None:
            return found

    if contains:
        contains = [normalize_col_name(item) for item in contains]
        for col in df.columns:
            col_key = normalize_col_name(col)
            if any(item in col_key for item in contains):
                return col

    return None


def find_user_column(df: pd.DataFrame):
    return find_column(
        df,
        ["UserID", "User ID", "Client ID", "ClientID", "Login ID", "LoginID"],
        contains=["userid", "user", "clientid", "loginid"],
    )


def find_alias_column(df: pd.DataFrame):
    return find_column(df, ["Alias", "User Alias", "Client Name"], contains=["alias"])


def find_mtm_column(df: pd.DataFrame):
    return find_column(
        df,
        ["All MTM", "MTM", "Save MTM", "Total MTM", "Net MTM", "MTM Value", "PNL", "P&L"],
        contains=["allmtm", "savemtm", "totalmtm", "netmtm", "mtm", "pnl"],
    )


def find_max_loss_column(df: pd.DataFrame):
    return find_column(
        df,
        ["MAX_LOSS", "Max Loss", "max_loss", "MaxLoss", "Maximum Loss"],
        contains=["maxloss", "maximumloss"],
    )


def find_orderbook_user_column(df: pd.DataFrame):
    return find_column(df, ["User ID", "UserID"], contains=["userid", "user"])


def find_orderbook_status_column(df: pd.DataFrame):
    return find_column(df, ["Status", "Order Status"], contains=["status"])


def find_transaction_column(df: pd.DataFrame):
    return find_column(df, ["Transaction", "Side", "Transaction Type"], contains=["transaction", "side"])


def find_quantity_column(df: pd.DataFrame):
    return find_column(df, ["Quantity", "Qty"], contains=["quantity", "qty"])


def find_avg_price_column(df: pd.DataFrame):
    return find_column(
        df,
        ["Avg Price", "Average Price", "AvgPrice", "Executed Price", "Price"],
        contains=["avgprice", "averageprice", "executedprice", "price"],
    )


def find_symbol_column(df: pd.DataFrame):
    return find_column(df, ["Symbol"], contains=["symbol"])


def find_order_id_column(df: pd.DataFrame):
    return find_column(df, ["Order ID", "OrderID"], contains=["orderid"])


def find_order_time_column(df: pd.DataFrame):
    return find_column(df, ["Order Time", "Order Tim", "Time"], contains=["ordertime", "time"])


def find_total_orders_column(df: pd.DataFrame):
    return find_column(df, ["Total Orders", "Total Ord"], contains=["totalorders", "totalord"])


def find_server_column(df: pd.DataFrame):
    return find_column(df, ["SERVER", "Server"], contains=["server"])


def find_algo_column(df: pd.DataFrame):
    return find_column(df, ["ALGO", "Algo"], contains=["algo"])


def find_allocation_column(df: pd.DataFrame):
    return find_column(df, ["ALLOCATION", "Allocation", "ALLOCATI"], contains=["allocation", "allocati"])


def find_total_lots_column(df: pd.DataFrame):
    return find_column(df, ["Total Lots"], contains=["totallots", "lots"])


def find_date_column(df: pd.DataFrame):
    return find_column(df, ["DATE", "Date"], contains=["date"])


def read_save_mtm_file(save_mtm_file) -> pd.DataFrame:
    save_mtm_file.seek(0)
    filename = save_mtm_file.name.lower()

    if filename.endswith(".csv"):
        frames = [pd.read_csv(save_mtm_file)]
    else:
        sheets = pd.read_excel(save_mtm_file, sheet_name=None)
        frames = list(sheets.values())

    mtm_frames = []
    max_loss_frames = []
    for frame in frames:
        user_col = find_user_column(frame)
        mtm_col = find_mtm_column(frame)
        max_loss_col = find_max_loss_column(frame)
        if not user_col:
            continue

        if mtm_col:
            tmp = frame[[user_col, mtm_col]].copy()
            tmp.columns = ["UserID_Key", "Save_MTM"]
            tmp["UserID_Key"] = tmp["UserID_Key"].apply(normalize_user_id)
            tmp["Save_MTM"] = to_number_series(tmp["Save_MTM"]).fillna(0)
            tmp = tmp[tmp["UserID_Key"] != ""]
            mtm_frames.append(tmp)

        if max_loss_col:
            tmp = frame[[user_col, max_loss_col]].copy()
            tmp.columns = ["UserID_Key", "Save_Max_Loss"]
            tmp["UserID_Key"] = tmp["UserID_Key"].apply(normalize_user_id)
            tmp["Save_Max_Loss"] = to_number_series(tmp["Save_Max_Loss"])
            tmp = tmp[tmp["UserID_Key"] != ""]
            max_loss_frames.append(tmp)

    if not mtm_frames:
        raise ValueError("Could not find UserID and MTM columns in Save MTM file.")

    mtm_df = pd.concat(mtm_frames, ignore_index=True)
    result_df = mtm_df.groupby("UserID_Key", as_index=False)["Save_MTM"].sum()
    if max_loss_frames:
        max_loss_df = pd.concat(max_loss_frames, ignore_index=True)
        max_loss_df = max_loss_df.groupby("UserID_Key", as_index=False)["Save_Max_Loss"].first()
        result_df = result_df.merge(max_loss_df, on="UserID_Key", how="left")
    else:
        result_df["Save_Max_Loss"] = pd.NA

    return result_df


def read_summary_mtm_from_sheets(sum_file) -> pd.DataFrame:
    sum_file.seek(0)
    sheets = pd.read_excel(sum_file, sheet_name=None)

    mtm_frames = []
    for sheet_name, frame in sheets.items():
        if sheet_name.strip().lower() == "users":
            continue

        user_col = find_user_column(frame)
        mtm_col = find_mtm_column(frame)
        if not user_col or not mtm_col:
            continue

        tmp = frame[[user_col, mtm_col]].copy()
        tmp.columns = ["UserID_Key", "Summary_MTM"]
        tmp["UserID_Key"] = tmp["UserID_Key"].apply(normalize_user_id)
        tmp["Summary_MTM"] = to_number_series(tmp["Summary_MTM"]).fillna(0)
        tmp = tmp[tmp["UserID_Key"] != ""]
        mtm_frames.append(tmp)

    if not mtm_frames:
        return pd.DataFrame(columns=["UserID_Key", "Summary_MTM"])

    summary_mtm_df = pd.concat(mtm_frames, ignore_index=True)
    return summary_mtm_df.groupby("UserID_Key", as_index=False)["Summary_MTM"].sum()


def read_algo_ui_orderbook_users(algo_ui_file, server_code: str) -> pd.DataFrame:
    algo_ui_file.seek(0)
    filename = algo_ui_file.name.lower()

    if filename.endswith(".csv"):
        frames = [pd.read_csv(algo_ui_file)]
    else:
        sheets = pd.read_excel(algo_ui_file, sheet_name=None)
        frames = list(sheets.values())

    user_frames = []
    for frame in frames:
        user_col = find_user_column(frame)
        if not user_col:
            user_col = find_orderbook_user_column(frame)
        if not user_col:
            continue

        tmp = pd.DataFrame()
        tmp["Detected_Server"] = server_code
        tmp["Source_Algo_UI_Orderbook"] = algo_ui_file.name
        tmp["Algo_UI_UserID"] = frame[user_col].astype(str).str.strip()
        tmp["UserID_Key"] = tmp["Algo_UI_UserID"].apply(normalize_user_id)
        tmp = tmp[tmp["UserID_Key"] != ""]
        user_frames.append(tmp)

    if not user_frames:
        raise ValueError("Could not find UserID column in Algo UI Orderbook file.")

    users_df = pd.concat(user_frames, ignore_index=True)
    return users_df.drop_duplicates(subset=["UserID_Key"]).copy()


def read_orderbook_rows(ob_file, server_code: str) -> pd.DataFrame:
    ob_file.seek(0)
    df_ob = clean_column_names(pd.read_csv(ob_file))

    user_col = find_orderbook_user_column(df_ob)
    status_col = find_orderbook_status_column(df_ob)
    transaction_col = find_transaction_column(df_ob)
    quantity_col = find_quantity_column(df_ob)
    avg_price_col = find_avg_price_column(df_ob)

    missing = []
    if not user_col:
        missing.append("User ID")
    if not status_col:
        missing.append("Status")
    if not transaction_col:
        missing.append("Transaction")
    if not quantity_col:
        missing.append("Quantity")
    if not avg_price_col:
        missing.append("Avg Price")
    if missing:
        raise ValueError(f"Could not find required Orderbook columns: {', '.join(missing)}.")

    alias_col = find_alias_column(df_ob)
    symbol_col = find_symbol_column(df_ob)
    order_id_col = find_order_id_column(df_ob)
    order_time_col = find_order_time_column(df_ob)

    df_norm = pd.DataFrame()
    df_norm["Detected_Server"] = server_code
    df_norm["Source_Orderbook"] = ob_file.name
    df_norm["UserID"] = df_ob[user_col].astype(str).str.strip()
    df_norm["UserID_Key"] = df_norm["UserID"].apply(normalize_user_id)
    df_norm["User_Alias"] = df_ob[alias_col].astype(str).str.strip() if alias_col else ""
    df_norm["Symbol"] = df_ob[symbol_col].astype(str).str.strip() if symbol_col else ""
    df_norm["Order_ID"] = df_ob[order_id_col].astype(str).str.strip() if order_id_col else ""
    df_norm["Order_Time"] = df_ob[order_time_col].astype(str).str.strip() if order_time_col else ""
    df_norm["Status"] = df_ob[status_col].astype(str).str.strip().str.upper()

    transaction_type = df_ob[transaction_col].astype(str).str.strip().str.upper()
    transaction_type = transaction_type.replace({"B": "BUY", "S": "SELL"})
    df_norm["Transaction_Type"] = transaction_type

    df_norm["Quantity"] = to_number_series(df_ob[quantity_col]).fillna(0)
    df_norm["Avg_Price"] = to_number_series(df_ob[avg_price_col]).fillna(0)
    df_norm["Is_Complete"] = df_norm["Status"].eq("COMPLETE")
    df_norm["Buy_Quantity"] = (
        df_norm["Quantity"].where(df_norm["Is_Complete"] & df_norm["Transaction_Type"].eq("BUY"), 0)
    )
    df_norm["Sell_Quantity"] = (
        df_norm["Quantity"].where(df_norm["Is_Complete"] & df_norm["Transaction_Type"].eq("SELL"), 0)
    )
    df_norm["Buy_Value"] = (
        df_norm["Avg_Price"] * df_norm["Quantity"]
    ).where(df_norm["Is_Complete"] & df_norm["Transaction_Type"].eq("BUY"), 0)
    df_norm["Sell_Value"] = (
        df_norm["Avg_Price"] * df_norm["Quantity"]
    ).where(df_norm["Is_Complete"] & df_norm["Transaction_Type"].eq("SELL"), 0)

    return df_norm[df_norm["UserID_Key"] != ""].copy()


def read_summary_users(sum_file, server_code: str) -> pd.DataFrame:
    sum_file.seek(0)
    df_sum = pd.read_excel(sum_file, sheet_name="Users")

    user_col = find_user_column(df_sum)
    if not user_col:
        raise ValueError('Could not find "UserID" in Summary Users sheet.')

    alias_col = find_alias_column(df_sum)
    server_col = find_server_column(df_sum)
    algo_col = find_algo_column(df_sum)
    total_orders_col = find_total_orders_column(df_sum)
    mtm_col = find_mtm_column(df_sum)
    max_loss_col = find_max_loss_column(df_sum)
    allocation_col = find_allocation_column(df_sum)
    total_lots_col = find_total_lots_column(df_sum)
    date_col = find_date_column(df_sum)

    df_norm = pd.DataFrame()
    df_norm["Detected_Server"] = server_code
    df_norm["Source_Summary"] = sum_file.name
    df_norm["UserID"] = df_sum[user_col].astype(str).str.strip()
    df_norm["UserID_Key"] = df_norm["UserID"].apply(normalize_user_id)
    df_norm["Alias"] = df_sum[alias_col].astype(str).str.strip() if alias_col else ""
    df_norm["SERVER"] = df_sum[server_col].astype(str).str.strip() if server_col else server_code
    df_norm["ALGO"] = df_sum[algo_col].astype(str).str.strip() if algo_col else ""
    df_norm["Total Orders"] = to_number_series(df_sum[total_orders_col]).fillna(0) if total_orders_col else 0
    df_norm["Summary_MTM"] = to_number_series(df_sum[mtm_col]) if mtm_col else pd.NA
    df_norm["Summary_Max_Loss"] = to_number_series(df_sum[max_loss_col]) if max_loss_col else pd.NA
    df_norm["Allocation"] = to_number_series(df_sum[allocation_col]).fillna(0) if allocation_col else 0
    df_norm["Allocation_Percent"] = df_norm["Allocation"].fillna(0) * 100
    df_norm["Total_Lots"] = to_number_series(df_sum[total_lots_col]).fillna(0) if total_lots_col else 0
    df_norm["Summary_Date"] = df_sum[date_col].astype(str).str.strip() if date_col else ""
    df_norm = df_norm[df_norm["UserID_Key"] != ""].copy()

    if "Summary_MTM" in df_norm.columns and df_norm["Summary_MTM"].notna().any():
        return df_norm

    fallback_mtm = read_summary_mtm_from_sheets(sum_file)
    if not fallback_mtm.empty:
        df_norm = df_norm.drop(columns=["Summary_MTM"], errors="ignore")
        df_norm = df_norm.merge(fallback_mtm, on="UserID_Key", how="left")
    else:
        df_norm["Summary_MTM"] = pd.NA

    return df_norm


def apply_mtm_status(diff):
    if pd.isna(diff):
        return "Missing"
    if abs(diff) == 0:
        return "OK"
    if abs(diff) > 2000:
        return "V.Not OK"
    return "Not OK"


def values_match_by_abs(left, right) -> bool:
    if pd.isna(left) or pd.isna(right):
        return False
    return abs(abs(float(left)) - abs(float(right))) < 0.01


def prepare_output_df(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()

    output_df = df.copy()
    if {"Allocation", "Allocation_Percent"}.issubset(output_df.columns):
        allocation = pd.to_numeric(output_df["Allocation"], errors="coerce")
        allocation_percent = pd.to_numeric(output_df["Allocation_Percent"], errors="coerce")
        output_df["Allocation_Percent"] = (allocation_percent / allocation.replace(0, pd.NA)) / 100

    hidden_cols = [
        "Source_Orderbook",
        "Source_Summary",
        "Source_Save_MTM",
        "Source_Algo_UI_Orderbook",
        "UserID_Key",
        "Allocation",
    ]
    return output_df.drop(columns=hidden_cols, errors="ignore")


def build_analysis_df(
    orderbook_rows: pd.DataFrame,
    summary_rows: pd.DataFrame,
    reconciliation_rows: pd.DataFrame,
    server_code: str,
    orderbook_name: str,
    summary_name: str,
) -> pd.DataFrame:
    orderbook_agg = (
        orderbook_rows.groupby("UserID_Key", as_index=False)
        .agg(
            Orderbook_UserID=("UserID", "first"),
            Orderbook_Alias=("User_Alias", "first"),
            Buy_Quantity=("Buy_Quantity", "sum"),
            Sell_Quantity=("Sell_Quantity", "sum"),
            Buy_Value=("Buy_Value", "sum"),
            Sell_Value=("Sell_Value", "sum"),
            Completed_Order_Count=("Is_Complete", "sum"),
        )
    )

    analysis_df = summary_rows.merge(orderbook_agg, on="UserID_Key", how="outer")

    analysis_df["UserID"] = analysis_df["UserID"].fillna(analysis_df["Orderbook_UserID"])
    analysis_df["Alias"] = analysis_df["Alias"].fillna(analysis_df["Orderbook_Alias"])
    analysis_df["SERVER"] = analysis_df["SERVER"].fillna(server_code)
    analysis_df["ALGO"] = analysis_df["ALGO"].fillna("")
    analysis_df["Total Orders"] = pd.to_numeric(analysis_df["Total Orders"], errors="coerce").fillna(0)
    analysis_df["Allocation"] = pd.to_numeric(analysis_df["Allocation"], errors="coerce").fillna(0)
    analysis_df["Allocation_Percent"] = pd.to_numeric(
        analysis_df["Allocation_Percent"], errors="coerce"
    ).fillna(analysis_df["Allocation"] * 100)
    analysis_df["Buy_Quantity"] = pd.to_numeric(analysis_df["Buy_Quantity"], errors="coerce").fillna(0)
    analysis_df["Sell_Quantity"] = pd.to_numeric(analysis_df["Sell_Quantity"], errors="coerce").fillna(0)
    analysis_df["Buy_Value"] = pd.to_numeric(analysis_df["Buy_Value"], errors="coerce").fillna(0)
    analysis_df["Sell_Value"] = pd.to_numeric(analysis_df["Sell_Value"], errors="coerce").fillna(0)
    analysis_df["Completed_Order_Count"] = pd.to_numeric(
        analysis_df["Completed_Order_Count"], errors="coerce"
    ).fillna(0)
    analysis_df["PnL"] = analysis_df["Sell_Value"] - analysis_df["Buy_Value"]
    analysis_df["PnL_Percent"] = analysis_df["Allocation_Percent"]
    analysis_df["Detected_Server"] = server_code
    analysis_df["Source_Orderbook"] = orderbook_name
    analysis_df["Source_Summary"] = summary_name

    recon_cols = [
        "UserID_Key",
        "Save_MTM",
        "MTM_Diff",
        "MTM_Status",
    ]
    if not reconciliation_rows.empty:
        analysis_df = analysis_df.merge(
            reconciliation_rows[recon_cols].drop_duplicates(subset=["UserID_Key"]),
            on="UserID_Key",
            how="left",
        )
    else:
        analysis_df["Save_MTM"] = pd.NA
        analysis_df["MTM_Diff"] = pd.NA
        analysis_df["MTM_Status"] = ""

    ordered_cols = [
        "Detected_Server",
        "Source_Orderbook",
        "Source_Summary",
        "SERVER",
        "UserID",
        "Alias",
        "ALGO",
        "Buy_Quantity",
        "Sell_Quantity",
        "Buy_Value",
        "Sell_Value",
        "PnL",
        "Allocation",
        "PnL_Percent",
        "Completed_Order_Count",
        "Total Orders",
        "Summary_MTM",
        "Summary_Max_Loss",
        "Save_MTM",
        "Save_Max_Loss",
        "Max_Loss_Diff",
        "Max_Loss_Match",
        "MTM_Diff",
        "MTM_Status",
    ]
    return analysis_df[[col for col in ordered_cols if col in analysis_df.columns]].copy()


def build_algo_ui_match_df(
    algo_ui_users: pd.DataFrame,
    orderbook_rows: pd.DataFrame,
    summary_rows: pd.DataFrame,
    server_code: str,
) -> pd.DataFrame:
    if algo_ui_users.empty and orderbook_rows.empty and summary_rows.empty:
        return pd.DataFrame()

    sources = []
    if not algo_ui_users.empty:
        sources.append(
            algo_ui_users[["UserID_Key", "Algo_UI_UserID", "Source_Algo_UI_Orderbook"]].rename(
                columns={"Algo_UI_UserID": "Display_UserID"}
            )
        )
    if not orderbook_rows.empty:
        sources.append(
            orderbook_rows[["UserID_Key", "UserID"]].rename(columns={"UserID": "Display_UserID"})
        )
    if not summary_rows.empty:
        sources.append(
            summary_rows[["UserID_Key", "UserID"]].rename(columns={"UserID": "Display_UserID"})
        )

    users_df = pd.concat(sources, ignore_index=True)
    users_df = users_df[users_df["UserID_Key"] != ""].copy()
    users_df["Source_Algo_UI_Orderbook"] = users_df.get("Source_Algo_UI_Orderbook", "")
    users_df["Source_Algo_UI_Orderbook"] = users_df["Source_Algo_UI_Orderbook"].fillna("")
    users_df = (
        users_df.sort_values(["UserID_Key", "Source_Algo_UI_Orderbook"], ascending=[True, False])
        .drop_duplicates(subset=["UserID_Key"])
        .copy()
    )

    algo_ui_user_ids = set(algo_ui_users["UserID_Key"].dropna().unique()) if not algo_ui_users.empty else set()
    orderbook_user_ids = set(orderbook_rows["UserID_Key"].dropna().unique()) if not orderbook_rows.empty else set()
    summary_user_ids = set(summary_rows["UserID_Key"].dropna().unique()) if not summary_rows.empty else set()

    users_df["Detected_Server"] = server_code
    users_df["UserID"] = users_df["Display_UserID"]
    users_df["userid_in_algo_ui_orderbook"] = users_df["UserID_Key"].isin(algo_ui_user_ids)
    users_df["userid_in_orderbook"] = users_df["UserID_Key"].isin(orderbook_user_ids)
    users_df["userid_in_summary"] = users_df["UserID_Key"].isin(summary_user_ids)

    presence_cols = ["userid_in_algo_ui_orderbook", "userid_in_orderbook", "userid_in_summary"]
    users_df["Not_Matched_In"] = users_df.apply(
        lambda row: ", ".join(
            label
            for col, label in [
                ("userid_in_algo_ui_orderbook", "Algo UI Orderbook"),
                ("userid_in_orderbook", "Orderbook"),
                ("userid_in_summary", "Summary"),
            ]
            if not bool(row[col])
        ),
        axis=1,
    )
    users_df = users_df[~users_df[presence_cols].all(axis=1)].copy()

    ordered_cols = [
        "Detected_Server",
        "Source_Algo_UI_Orderbook",
        "UserID",
        "userid_in_algo_ui_orderbook",
        "userid_in_orderbook",
        "userid_in_summary",
        "Not_Matched_In",
    ]
    return users_df[[col for col in ordered_cols if col in users_df.columns]].copy()


def process_pair(ob_file, sum_file, save_mtm_file, algo_ui_file, server_code: str):
    orderbook_rows = read_orderbook_rows(ob_file, server_code)
    summary_rows = read_summary_users(sum_file, server_code)
    algo_ui_users = read_algo_ui_orderbook_users(algo_ui_file, server_code) if algo_ui_file else pd.DataFrame()

    completed_order_counts = (
        orderbook_rows[orderbook_rows["Is_Complete"]]
        .groupby("UserID_Key")
        .size()
        .rename("Total_orders_in_orderbook")
    )

    reconciliation_rows = summary_rows.copy()
    reconciliation_rows = reconciliation_rows.merge(
        completed_order_counts, left_on="UserID_Key", right_index=True, how="left"
    )
    reconciliation_rows["Total_orders_in_orderbook"] = (
        reconciliation_rows["Total_orders_in_orderbook"].fillna(0).astype(int)
    )
    reconciliation_rows["Orders_Match"] = (
        reconciliation_rows["Total Orders"] == reconciliation_rows["Total_orders_in_orderbook"]
    )
    reconciliation_rows["Orders_Diff"] = (
        reconciliation_rows["Total Orders"] - reconciliation_rows["Total_orders_in_orderbook"]
    )
    reconciliation_rows["userid_in_orderbook"] = reconciliation_rows["UserID_Key"].isin(
        orderbook_rows["UserID_Key"].unique()
    )
    if not algo_ui_users.empty:
        reconciliation_rows["userid_in_algo_ui_orderbook"] = reconciliation_rows["UserID_Key"].isin(
            algo_ui_users["UserID_Key"].unique()
        )
        reconciliation_rows["Source_Algo_UI_Orderbook"] = algo_ui_file.name
    else:
        reconciliation_rows["userid_in_algo_ui_orderbook"] = pd.NA
        reconciliation_rows["Source_Algo_UI_Orderbook"] = ""

    if save_mtm_file:
        mtm_df = read_save_mtm_file(save_mtm_file)
        reconciliation_rows = reconciliation_rows.merge(mtm_df, on="UserID_Key", how="left")
        reconciliation_rows["MTM_Diff"] = reconciliation_rows["Summary_MTM"] - reconciliation_rows["Save_MTM"]
        reconciliation_rows["MTM_Status"] = reconciliation_rows["MTM_Diff"].apply(apply_mtm_status)
        reconciliation_rows["userid_in_save_mtm"] = reconciliation_rows["Save_MTM"].notna()
        reconciliation_rows["Max_Loss_Match"] = reconciliation_rows.apply(
            lambda row: values_match_by_abs(row.get("Summary_Max_Loss"), row.get("Save_Max_Loss")),
            axis=1,
        )
        reconciliation_rows["Max_Loss_Diff"] = (
            reconciliation_rows["Summary_Max_Loss"].abs() - reconciliation_rows["Save_Max_Loss"].abs()
        )
        reconciliation_rows["Source_Save_MTM"] = save_mtm_file.name
    else:
        reconciliation_rows["Save_MTM"] = pd.NA
        reconciliation_rows["Save_Max_Loss"] = pd.NA
        reconciliation_rows["Max_Loss_Diff"] = pd.NA
        reconciliation_rows["Max_Loss_Match"] = pd.NA
        reconciliation_rows["MTM_Diff"] = pd.NA
        reconciliation_rows["MTM_Status"] = "Save MTM not uploaded"
        reconciliation_rows["userid_in_save_mtm"] = False
        reconciliation_rows["Source_Save_MTM"] = ""

    reconciliation_rows["Source_Orderbook"] = ob_file.name
    reconciliation_rows["Source_Summary"] = sum_file.name
    reconciliation_rows["Detected_Server"] = server_code

    analysis_df = build_analysis_df(
        orderbook_rows,
        summary_rows,
        reconciliation_rows,
        server_code,
        ob_file.name,
        sum_file.name,
    )
    algo_ui_match_df = (
        build_algo_ui_match_df(algo_ui_users, orderbook_rows, summary_rows, server_code)
        if algo_ui_file
        else pd.DataFrame()
    )

    return {
        "reconciliation": reconciliation_rows,
        "analysis": analysis_df,
        "algo_ui_match": algo_ui_match_df,
        "orderbook_rows": orderbook_rows,
        "summary_rows": summary_rows,
        "algo_ui_users": algo_ui_users,
    }


def build_processing_bundle(orderbook_files, summary_files, save_mtm_files, algo_ui_files):
    if not orderbook_files or not summary_files:
        raise ValueError("Please upload both Orderbook and Summary files.")

    ob_map = {extract_server_code(file.name): file for file in orderbook_files}
    sum_map = {extract_server_code(file.name): file for file in summary_files}
    mtm_map = {extract_server_code(file.name): file for file in save_mtm_files} if save_mtm_files else {}
    algo_ui_map = {extract_server_code(file.name): file for file in algo_ui_files} if algo_ui_files else {}
    common_mtm_file = mtm_map.get("UNKNOWN")
    common_algo_ui_file = algo_ui_map.get("UNKNOWN")

    all_codes = set(ob_map.keys()) | set(sum_map.keys())
    all_codes.discard("UNKNOWN")

    matched_pairs = []
    unmatched_ob = []
    unmatched_sum = []

    for code in sorted(all_codes):
        ob_file = ob_map.get(code)
        sum_file = sum_map.get(code)
        save_mtm_file = mtm_map.get(code) or common_mtm_file
        algo_ui_file = algo_ui_map.get(code) or common_algo_ui_file

        if ob_file and sum_file:
            matched_pairs.append((ob_file, sum_file, save_mtm_file, algo_ui_file, code))
        elif ob_file:
            unmatched_ob.append(ob_file.name)
        elif sum_file:
            unmatched_sum.append(sum_file.name)

    if not matched_pairs:
        raise ValueError("No matches found. Check that file names contain VS1, VS8, VS19 and similar server codes.")

    reconciliation_frames = []
    analysis_frames = []
    algo_ui_match_frames = []
    max_loss_mismatch_frames = []
    orderbook_frames = []
    summary_frames = []
    algo_ui_frames = []
    errors = []

    for ob_file, sum_file, save_mtm_file, algo_ui_file, code in matched_pairs:
        try:
            pair_result = process_pair(ob_file, sum_file, save_mtm_file, algo_ui_file, code)
            reconciliation_frames.append(pair_result["reconciliation"])
            analysis_frames.append(pair_result["analysis"])
            algo_ui_match_frames.append(pair_result["algo_ui_match"])
            max_loss_mismatch_frames.append(pair_result["reconciliation"])
            orderbook_frames.append(pair_result["orderbook_rows"])
            summary_frames.append(pair_result["summary_rows"])
            algo_ui_frames.append(pair_result["algo_ui_users"])
        except Exception as exc:
            errors.append(f"{code}: {exc}")

    if not reconciliation_frames:
        raise ValueError("No files could be processed.")

    final_df = pd.concat(reconciliation_frames, ignore_index=True)
    analysis_df = pd.concat(analysis_frames, ignore_index=True) if analysis_frames else pd.DataFrame()
    algo_ui_match_df = pd.concat(algo_ui_match_frames, ignore_index=True) if algo_ui_match_frames else pd.DataFrame()
    max_loss_mismatch_df = (
        pd.concat(max_loss_mismatch_frames, ignore_index=True) if max_loss_mismatch_frames else pd.DataFrame()
    )
    orderbook_df = pd.concat(orderbook_frames, ignore_index=True) if orderbook_frames else pd.DataFrame()
    summary_df = pd.concat(summary_frames, ignore_index=True) if summary_frames else pd.DataFrame()
    algo_ui_df = pd.concat(algo_ui_frames, ignore_index=True) if algo_ui_frames else pd.DataFrame()

    ordered_cols = [
        "Detected_Server",
        "Source_Orderbook",
        "Source_Summary",
        "Source_Save_MTM",
        "Source_Algo_UI_Orderbook",
        "SERVER",
        "UserID",
        "Alias",
        "ALGO",
        "Total Orders",
        "Total_orders_in_orderbook",
        "Orders_Match",
        "Orders_Diff",
        "userid_in_orderbook",
        "userid_in_algo_ui_orderbook",
        "Summary_MTM",
        "Save_MTM",
        "Summary_Max_Loss",
        "Save_Max_Loss",
        "Max_Loss_Diff",
        "Max_Loss_Match",
        "MTM_Diff",
        "MTM_Status",
        "userid_in_save_mtm",
        "Allocation",
        "Allocation_Percent",
    ]
    final_df = final_df[
        [col for col in ordered_cols if col in final_df.columns]
        + [col for col in final_df.columns if col not in ordered_cols]
    ]
    if "Max_Loss_Match" in max_loss_mismatch_df.columns:
        max_loss_mismatch_df = max_loss_mismatch_df[max_loss_mismatch_df["Max_Loss_Match"].eq(False)].copy()
    final_df = prepare_output_df(final_df)
    analysis_df = prepare_output_df(analysis_df)
    algo_ui_match_df = prepare_output_df(algo_ui_match_df)
    max_loss_mismatch_df = prepare_output_df(max_loss_mismatch_df)

    return {
        "matched_pairs": matched_pairs,
        "unmatched_orderbooks": unmatched_ob,
        "unmatched_summaries": unmatched_sum,
        "errors": errors,
        "reconciliation_df": final_df,
        "analysis_df": analysis_df,
        "algo_ui_match_df": algo_ui_match_df,
        "max_loss_mismatch_df": max_loss_mismatch_df,
        "orderbook_df": orderbook_df,
        "summary_df": summary_df,
        "algo_ui_df": algo_ui_df,
    }


def render_processing_bundle(bundle):
    st.write(f"**Found {len(bundle['matched_pairs'])} matched server(s)**")
    for ob_file, sum_file, save_mtm_file, algo_ui_file, code in bundle["matched_pairs"]:
        mtm_name = save_mtm_file.name if save_mtm_file else "No Save MTM file"
        algo_ui_name = algo_ui_file.name if algo_ui_file else "No Algo UI Orderbook file"
        st.success(f"{code}: {ob_file.name} <-> {sum_file.name} <-> {mtm_name} <-> {algo_ui_name}")

    if bundle["unmatched_orderbooks"]:
        st.warning(f"No Summary found for: {', '.join(bundle['unmatched_orderbooks'])}")
    if bundle["unmatched_summaries"]:
        st.warning(f"No Orderbook found for: {', '.join(bundle['unmatched_summaries'])}")
    if bundle["errors"]:
        for err in bundle["errors"]:
            st.error(f"Error processing {err}")

    final_df = bundle["reconciliation_df"]
    analysis_df = bundle["analysis_df"]
    algo_ui_match_df = bundle["algo_ui_match_df"]
    max_loss_mismatch_df = bundle["max_loss_mismatch_df"]

    st.success(f"Processed {len(bundle['matched_pairs'])} servers and {len(final_df):,} reconciliation rows")

    status_counts = final_df["MTM_Status"].value_counts(dropna=False) if "MTM_Status" in final_df else pd.Series(dtype=int)
    c1, c2, c3 = st.columns(3)
    c1.metric("MTM OK", int(status_counts.get("OK", 0)))
    c2.metric("MTM Not OK", int(status_counts.get("Not OK", 0)))
    c3.metric("MTM V.Not OK", int(status_counts.get("V.Not OK", 0)))

    st.subheader("Reconciliation Output")
    st.dataframe(final_df, width="stretch")

    if not analysis_df.empty:
        st.subheader("Analysis Preview")
        a1, a2, a3 = st.columns(3)
        a1.metric("Users", int(analysis_df["UserID"].nunique()))
        a2.metric("Total Sell Value", f"{analysis_df['Sell_Value'].sum():,.2f}")
        a3.metric("Total PnL", f"{analysis_df['PnL'].sum():,.2f}")
        st.dataframe(analysis_df, width="stretch")

    if not algo_ui_match_df.empty:
        st.subheader("Algo UI Orderbook UserID Not Matched")
        m1, m2, m3 = st.columns(3)
        m1.metric("Not Matched Users", int(algo_ui_match_df["UserID"].nunique()))
        m2.metric("Missing In Orderbook", int((~algo_ui_match_df["userid_in_orderbook"]).sum()))
        m3.metric("Missing In Summary", int((~algo_ui_match_df["userid_in_summary"]).sum()))
        st.dataframe(algo_ui_match_df, width="stretch")
    elif not bundle["algo_ui_df"].empty:
        st.success("All Algo UI Orderbook, Orderbook, and Summary UserIDs match.")

    if not max_loss_mismatch_df.empty:
        st.subheader("Max Loss Not Matched")
        st.write(f"**Found {len(max_loss_mismatch_df):,} Max Loss mismatch row(s)**")
        st.dataframe(max_loss_mismatch_df, width="stretch")

    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        final_df.to_excel(writer, sheet_name="Reconciliation", index=False)
        if not analysis_df.empty:
            analysis_df.to_excel(writer, sheet_name="View_Analysis", index=False)
        if not algo_ui_match_df.empty:
            algo_ui_match_df.to_excel(writer, sheet_name="Algo_UI_UserID_Match", index=False)
        if not max_loss_mismatch_df.empty:
            max_loss_mismatch_df.to_excel(writer, sheet_name="Max_Loss_Not_Matched", index=False)
        for server in final_df["Detected_Server"].dropna().astype(str).unique():
            srv_df = final_df[final_df["Detected_Server"] == server]
            srv_df.to_excel(writer, sheet_name=str(server)[:31], index=False)
    output.seek(0)

    st.download_button(
        label="Download Excel Report",
        data=output.getvalue(),
        file_name=f"Reconciliation_Report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="download_excel",
    )

    st.download_button(
        label="Download Reconciliation CSV",
        data=final_df.to_csv(index=False).encode(),
        file_name="reconciliation_data.csv",
        mime="text/csv",
        key="download_csv",
    )


with st.container():
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        orderbook_files = st.file_uploader(
            "Orderbook CSV Files",
            type="csv",
            accept_multiple_files=True,
            key="ob",
        )
    with col2:
        summary_files = st.file_uploader(
            "Summary Excel Files",
            type=["xlsx", "xls"],
            accept_multiple_files=True,
            key="sum",
        )
    with col3:
        save_mtm_files = st.file_uploader(
            "Save MTM Files",
            type=["csv", "xlsx", "xls"],
            accept_multiple_files=True,
            key="save_mtm",
            help="Optional. Upload one common Save MTM file, or one Save MTM file per VS server.",
        )
    with col4:
        algo_ui_files = st.file_uploader(
            "Algo UI Orderbook Files",
            type=["csv", "xlsx", "xls"],
            accept_multiple_files=True,
            key="algo_ui_orderbook",
            help="Optional. Upload one common Algo UI Orderbook file, or one file per VS server.",
        )

    process_clicked = st.button(
        "Process All Files",
        type="primary",
        width="stretch",
        key="go",
    )

    bundle = st.session_state.get("ordermatch_bundle")
    if process_clicked:
        try:
            with st.spinner("Processing files..."):
                bundle = build_processing_bundle(orderbook_files, summary_files, save_mtm_files, algo_ui_files)
            st.session_state["ordermatch_bundle"] = bundle
        except Exception as exc:
            st.error(str(exc))
            bundle = None

    if bundle:
        render_processing_bundle(bundle)

    if not bundle and not process_clicked:
        st.info("Upload your files, click `Process All Files`, then download the generated report when ready.")

st.caption(
    "PnL is calculated per UserID from completed orderbook rows as Sell Value minus Buy Value. "
    "The displayed PnL % follows your requested rule: Allocation x 100."
)
