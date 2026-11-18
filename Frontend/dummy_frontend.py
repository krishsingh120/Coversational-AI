import datetime as dt
import requests
import streamlit as st

st.set_page_config(page_title="Hospital Appointment Booking Portal", page_icon="🏥", layout="wide")

st.title("🏥 Dubai Hospital Appointment Booking Portal")
st.caption("Testing dashboard for the Voice Agent Appointment Backend")

base_url = st.text_input("Backend URL", "http://127.0.0.1:4444").rstrip("/")

# Connectivity status check
try:
    health_resp = requests.get(f"{base_url}/", timeout=2)
    if health_resp.status_code == 200:
        st.success("🟢 Backend is connected and online.")
    else:
        st.warning(f"🟡 Backend returned status code {health_resp.status_code}.")
except Exception:
    st.error("🔴 Unable to reach backend. Make sure the backend server is running on the URL above.")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("📅 Schedule Appointment")
    patient_name = st.text_input("Patient Name", key="schedule_name")
    reason = st.text_input("Reason", placeholder="e.g. General Checkup", key="schedule_reason")
    start_date = st.date_input("Date", value=dt.date.today() + dt.timedelta(days=1), key="schedule_date")
    start_time = st.time_input("Time", value=dt.time(9, 0), key="schedule_time")

    if st.button("Schedule Appointment", type="primary"):
        if not patient_name.strip():
            st.error("Patient name cannot be empty.")
        else:
            start_dt = dt.datetime.combine(start_date, start_time)
            payload = {
                "patient_name": patient_name.strip(),
                "reason": reason.strip() or None,
                "start_time": start_dt.isoformat(),
            }
            try:
                resp = requests.post(f"{base_url}/schedule_appointment/", json=payload, timeout=10)
                resp.raise_for_status()
                data = resp.json()
                st.success(
                    f"✅ Appointment scheduled successfully for **{data['patient_name']}** "
                    f"at **{data['start_time']}** (ID: {data['id']})"
                )
            except requests.HTTPError as err:
                try:
                    detail = resp.json().get("detail", str(err))
                except Exception:
                    detail = resp.text or str(err)
                st.error(f"Schedule failed: {detail}")
            except requests.RequestException as exc:
                st.error(f"Schedule failed: {exc}")

with col2:
    st.subheader("❌ Cancel Appointment")
    cancel_name = st.text_input("Patient Name to Cancel", key="cancel_name")
    cancel_date = st.date_input("Date of Appointment", key="cancel_date", value=dt.date.today())

    if st.button("Cancel Appointments"):
        if not cancel_name.strip():
            st.error("Patient name cannot be empty.")
        else:
            payload = {
                "patient_name": cancel_name.strip(),
                "date": cancel_date.isoformat(),
            }
            try:
                resp = requests.post(f"{base_url}/cancel_appointment/", json=payload, timeout=10)
                resp.raise_for_status()
                data = resp.json() if resp.content else {}
                count = data.get("canceled_count", 0)
                st.success(f"✅ Successfully canceled {count} appointment(s) for **{cancel_name.strip()}** on {cancel_date}.")
            except requests.HTTPError as err:
                try:
                    detail = resp.json().get("detail", str(err))
                except Exception:
                    detail = resp.text or str(err)
                st.error(f"Cancel failed: {detail}")
            except requests.RequestException as exc:
                st.error(f"Cancel failed: {exc}")

st.divider()

st.subheader("📋 View Appointments by Date")
appointments_date = st.date_input("Select Date", key="check_appointment_date", value=dt.date.today())
if st.button("Check Appointments"):
    try:
        # Note: Sending json body matching ListAppointmentRequest schema
        payload = {"date": appointments_date.isoformat()}
        resp = requests.post(f"{base_url}/list_appointments/", json=payload, timeout=10)
        resp.raise_for_status()
        records = resp.json()
        if records:
            st.dataframe(records, use_container_width=True, hide_index=True)
            st.info(f"Total active appointments found: {len(records)}")
        else:
            st.info(f"No active appointments found for {appointments_date}.")
    except requests.HTTPError as err:
        try:
            detail = resp.json().get("detail", str(err))
        except Exception:
            detail = resp.text or str(err)
        st.error(f"Could not load appointments: {detail}")
    except requests.RequestException as exc:
        st.warning(f"Could not load appointments: {exc}")
