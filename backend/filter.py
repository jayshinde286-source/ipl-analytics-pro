def get_priority_ipl_match(raw_matches):
    """
    Filters raw matches to strictly include only IPL matches.
    Prioritizes Live/In Progress matches, then upcoming matches.
    Returns the single most relevant match dictionary, or None if no IPL matches exist.
    """
    if not raw_matches:
        return None
        
    ipl_matches = []
    
    for match in raw_matches:
        name = str(match.get("name", "")).lower()
        series = str(match.get("series_name", "")).lower() # series_name or series or series_id depending on api structure
        
        # Strict checking for IPL
        if "ipl" in name or "indian premier league" in name or "ipl" in series or "indian premier league" in series:
            ipl_matches.append(match)
            
    if not ipl_matches:
        return None
        
    # Categorize by status to prioritize
    live_matches = []
    upcoming_matches = []
    finished_matches = []
    
    for m in ipl_matches:
        status = str(m.get("status", "")).lower()
        match_started = m.get("matchStarted", False)
        match_ended = m.get("matchEnded", False)
        
        if match_started and not match_ended:
            live_matches.append(m)
        elif not match_started:
            upcoming_matches.append(m)
        else:
            finished_matches.append(m)
            
    # Priority 1: Live Matches
    if live_matches:
        return live_matches[0]
        
    # Priority 2: Upcoming Matches
    if upcoming_matches:
        return upcoming_matches[0]
        
    # Priority 3: Finished Matches (fallback to show something at least)
    if finished_matches:
        return finished_matches[0]
        
    return None

# The extraction logic has been moved to backend/parser.py for better modularity.
