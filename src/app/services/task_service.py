from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskCreate,TaskUpdate,TaskPatch


def create_task(db: Session, task_data: TaskCreate, current_user: User) -> Task:
    #Here we create a new Python object using our SQLAlchemy Task model.
    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        status=task_data.status,
        priority=task_data.priority,
        due_date=task_data.due_date,
        user_id=current_user.id,
    )

    db.add(new_task)#here we want to insert this new Task object into the database
    db.commit()
    db.refresh(new_task)

    return new_task

def get_tasks(db: Session, current_user: User, skip: int = 0, limit: int = 10):
    return (
        db.query(Task)
        .filter(Task.user_id == current_user.id)#Retrieve only tasks owned by the logged-in user.
        .offset(skip)
        .limit(limit)
        .all()
    )

def get_task_by_id(db: Session, task_id: int, current_user: User):
    return (
        db.query(Task)
        .filter(
            Task.id == task_id,   #	Finds the requested task ID.
            Task.user_id == current_user.id#Ensure the task belongs to the logged-in user.
        )
        .first()
    )

def update_task(db: Session, task_id: int, task_data: TaskUpdate, current_user: User):
    task = (
        db.query(Task)
        .filter(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
        .first()
    )

    if task is None:
        return None

    task.title = task_data.title
    task.description = task_data.description
    task.status = task_data.status
    task.priority = task_data.priority
    task.due_date = task_data.due_date

    db.commit()
    db.refresh(task)

    return task


def patch_task(db: Session, task_id: int, task_data: TaskPatch, current_user: User):
    task = (
        db.query(Task)
        .filter(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
        .first()
    )

    if task is None:
        return None

    update_data = task_data.model_dump(exclude_unset=True)#excludes fields that the client didn't send in the request.

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task

def delete_task(db: Session, task_id: int, current_user: User):
    task = (
        db.query(Task)
        .filter(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
        .first()
    )

    if task is None:
        return None

    db.delete(task)
    db.commit()

    return True#Indicates the deletion was successful.

#allows a user to search their own tasks using search criteria
def search_tasks(db: Session, current_user: User, search_term: str, skip: int = 0, limit: int = 10):
    return (
        db.query(Task)
        .filter(
            Task.user_id == current_user.id,
            Task.title.ilike(f"%{search_term}%")#ilike() searches text without being case-sensitive in PostgreSQL.
        )
        .offset(skip)
        .limit(limit)
        .all()
    )
