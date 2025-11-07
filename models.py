from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from utils.db_connection import Base

class Team(Base):
    __tablename__ = "teams"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    short_name = Column(String)
    image_id = Column(Integer, nullable=True)

    players = relationship("Player", back_populates="team")

class Venue(Base):
    __tablename__ = "venues"
    id = Column(Integer, primary_key=True)
    ground = Column(String, nullable=False, unique=True)
    city = Column(String)
    timezone = Column(String)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    capacity = Column(Integer, nullable=True)

class Player(Base):
    __tablename__ = "players"
    id = Column(Integer, primary_key=True)
    full_name = Column(String, nullable=False)
    country = Column(String)
    playing_role = Column(String)
    batting_style = Column(String)
    bowling_style = Column(String)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)

    team = relationship("Team", back_populates="players")
    batting_stats = relationship("BattingStat", back_populates="player")
    bowling_stats = relationship("BowlingStat", back_populates="player")

class Match(Base):
    __tablename__ = "matches"
    id = Column(Integer, primary_key=True, autoincrement=True)
    match_uid = Column(String, unique=True, nullable=False)
    series_id = Column(Integer)
    series_name = Column(String)
    description = Column(String)
    format = Column(String)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    status = Column(String)
    state = Column(String)
    venue_id = Column(Integer, ForeignKey("venues.id"))
    team1_id = Column(Integer, ForeignKey("teams.id"))
    team2_id = Column(Integer, ForeignKey("teams.id"))
    winner_team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)

    venue = relationship("Venue")

class BattingStat(Base):
    __tablename__ = "batting_stats"
    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey("players.id"))
    match_id = Column(Integer, ForeignKey("matches.id"))
    innings_id = Column(Integer, nullable=True)
    runs = Column(Integer)
    wickets = Column(Integer, nullable=True)
    balls = Column(Float)
    fours = Column(Integer, nullable=True)
    sixes = Column(Integer, nullable=True)
    strike_rate = Column(Float, nullable=True)

    player = relationship("Player", back_populates="batting_stats")

class BowlingStat(Base):
    __tablename__ = "bowling_stats"
    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey("players.id"))
    match_id = Column(Integer, ForeignKey("matches.id"))
    innings_id = Column(Integer, nullable=True)
    overs = Column(Float)
    maidens = Column(Integer, nullable=True)
    runs_conceded = Column(Integer, nullable=True)
    wickets = Column(Integer)
    economy = Column(Float, nullable=True)

    player = relationship("Player", back_populates="bowling_stats")
