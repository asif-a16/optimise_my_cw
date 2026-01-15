import datetime
from typing import List

class Coursework:
    course_name: str
    course_id: int
    coursework_name: str
    release_date: datetime.datetime
    due_date: datetime.datetime
    duration: int
    work_intervals: List[tuple[datetime.datetime,datetime.datetime]]

    def  __init__(self, course_name, course_id, coursework_name, release_date, due_date, duration):
        self.course_name = course_name
        self.course_id = course_id
        self.coursework_name = coursework_name
        self.release_date = release_date
        self.due_date = due_date
        self.duration = duration
        self.work_intervals = []
