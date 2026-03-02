from dataclasses import dataclass, replace


@dataclass
class Member:
    full_name: str
    first_name: str
    last_name: str
    sid: str
    email: str
    role: str
    user_id: (
        str | None
    )  # used for modifying extensions, only present for 'student' accounts in a course
    num_submissions: int
    sections: str
    course_id: str

    def anonymized(self) -> "Member":
        """Return a copy of this Member with all personally identifiable fields cleared."""
        return replace(self, full_name="", first_name="", last_name="", sid="", email="")
