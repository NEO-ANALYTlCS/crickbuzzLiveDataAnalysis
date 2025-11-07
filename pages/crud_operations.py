import streamlit as st
from utils.db_connection import SessionLocal
from models import Player, Team 

def app():
    st.header("CRUD Operations")

    tab = st.tabs(["Create Player", "Manage Players", "Manage Teams"])

    with tab[0]:
        st.subheader("Create Player")
        with st.form("create_player", clear_on_submit=True):
            name = st.text_input("Full name")
            country = st.text_input("Country")
            role = st.selectbox("Playing role", ["Batsman", "Bowler", "All-rounder", "Wicket-keeper"])
            bat_style = st.text_input("Batting style (e.g. Right-hand bat)")
            bowl_style = st.text_input("Bowling style (e.g. Right-arm fast)")
            team_name = st.text_input("Team (optional)")
            submitted = st.form_submit_button("Create")

            if submitted:
                if not name.strip():
                    st.error("Full name is required.")
                else:
                    with SessionLocal() as session:
                        team_obj = None
                        if team_name.strip():
                            team_obj = session.query(Team).filter_by(name=team_name.strip()).first()
                            if not team_obj:
                                team_obj = Team(name=team_name.strip())
                                session.add(team_obj)
                                session.flush()

                        player = Player(
                            full_name=name.strip(),
                            country=country.strip() or None,
                            playing_role=role,
                            batting_style=bat_style.strip() or None,
                            bowling_style=bowl_style.strip() or None,
                            team_id=team_obj.id if team_obj else None
                        )
                        session.add(player)
                        session.commit()
                        st.success(f"Player '{player.full_name}' created (ID={player.id}).")

    with tab[1]:
        st.subheader("Update / Delete Player")
        with SessionLocal() as session:
            players = session.query(Player).order_by(Player.full_name).all()
            if not players:
                st.info("No players found. Create one from the 'Create Player' tab.")
            else:
                player_map = {f"{p.id} — {p.full_name}": p for p in players}
                sel = st.selectbox("Select player", [""] + list(player_map.keys()))
                if sel:
                    p = player_map[sel]
                    col1, col2 = st.columns(2)
                    with col1:
                        new_name = st.text_input("Full name", value=p.full_name)
                        new_country = st.text_input("Country", value=p.country or "")
                        new_bat = st.text_input("Batting style", value=p.batting_style or "")
                        new_bowl = st.text_input("Bowling style", value=p.bowling_style or "")
                        new_team = st.text_input("Team", value=(p.team.name if p.team else ""))
                    with col2:
                        roles = ["Batsman", "Bowler", "All-rounder", "Wicket-keeper"]
                        try:
                            idx = roles.index(p.playing_role) if p.playing_role in roles else 0
                        except Exception:
                            idx = 0
                        new_role = st.selectbox("Playing role", roles, index=idx)

                    if st.button("Update Player"):
                        if not new_name.strip():
                            st.error("Name cannot be empty.")
                        else:
                            team_obj = None
                            if new_team.strip():
                                team_obj = session.query(Team).filter_by(name=new_team.strip()).first()
                                if not team_obj:
                                    team_obj = Team(name=new_team.strip())
                                    session.add(team_obj)
                                    session.flush()

                            p.full_name = new_name.strip()
                            p.country = new_country.strip() or None
                            p.playing_role = new_role
                            p.batting_style = new_bat.strip() or None
                            p.bowling_style = new_bowl.strip() or None
                            p.team_id = team_obj.id if team_obj else None
                            session.commit()
                            st.success("Player updated.")

                    if st.button("Delete Player"):
                        confirm = st.confirm("Are you sure you want to delete this player?")
                        if confirm:
                            session.delete(p)
                            session.commit()
                            st.success("Player deleted.")

    with tab[2]:
        st.subheader("Teams")
        with SessionLocal() as session:
            teams = session.query(Team).order_by(Team.name).all()
            col_add, col_list = st.columns([1, 2])

            with col_add:
                st.markdown("**Create Team**")
                with st.form("create_team", clear_on_submit=True):
                    team_name = st.text_input("Team name")
                    team_short = st.text_input("Short name (optional)")
                    submitted_team = st.form_submit_button("Create Team")
                    if submitted_team:
                        if not team_name.strip():
                            st.error("Team name required.")
                        else:
                            existing = session.query(Team).filter_by(name=team_name.strip()).first()
                            if existing:
                                st.warning("Team already exists.")
                            else:
                                t = Team(name=team_name.strip(), short_name=team_short.strip() or None)
                                session.add(t)
                                session.commit()
                                st.success(f"Team '{t.name}' created (ID={t.id}).")

            with col_list:
                if not teams:
                    st.info("No teams yet.")
                else:
                    for t in teams:
                        st.write(f"- **{t.name}** (ID: {t.id}) — {t.short_name or ''}")