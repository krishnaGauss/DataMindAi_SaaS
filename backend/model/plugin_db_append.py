
def add_project_source_files(project_id: str, new_files: List[str]) -> bool:
    """Add files to project source_files list"""
    try:
        db = get_db()
        db.projects.update_one(
            {"project_id": project_id},
            {"$addToSet": {"source_files": {"$each": new_files}}}
        )
        return True
    except Exception as e:
        print(f"Error adding source files: {e}")
        return False


def add_project_source_urls(project_id: str, new_urls: List[str]) -> bool:
    """Add URLs to project source_urls list"""
    try:
        db = get_db()
        db.projects.update_one(
            {"project_id": project_id},
            {"$addToSet": {"source_urls": {"$each": new_urls}}}
        )
        return True
    except Exception as e:
        print(f"Error adding source urls: {e}")
        return False
