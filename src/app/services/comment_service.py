from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.comment import Comment
from app.models.user import User
from app.schemas.comment import CommentCreate


def create_comment(db: Session, task_id: int, comment_data: CommentCreate, current_user: User):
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

    comment = Comment(
        task_id=task_id,
        user_id=current_user.id,
        content=comment_data.content
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment

def get_comments(db: Session, task_id: int, current_user: User):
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

    return (
        db.query(Comment)
        .filter(Comment.task_id == task_id)
        .order_by(Comment.created_at.asc())
        .all()
    )

def get_comment_by_id(db: Session, task_id: int, comment_id: int, current_user: User):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if task is None:
        return None

    comment = (
        db.query(Comment)
        .filter(Comment.id == comment_id, Comment.task_id == task_id)
        .first()
    )

    return comment

def delete_comment(db: Session, task_id: int, comment_id: int, current_user: User):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if task is None:
        return None

    comment = (
        db.query(Comment)
        .filter(Comment.id == comment_id, Comment.task_id == task_id)
        .first()
    )

    if comment is None:
        return None

    db.delete(comment)
    db.commit()

    return True

