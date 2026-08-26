from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.models.site import ConstructionSite, SiteMember
from app.schemas.site import (
    ConstructionSiteCreate,
    ConstructionSiteUpdate,
    ConstructionSiteResponse,
    SiteMemberCreate,
    SiteMemberResponse
)
from app.dependences.auth import get_current_user


router = APIRouter(
    prefix="/construction-sites",
    tags=["Construction Sites"]
)


@router.post("",response_model=ConstructionSiteResponse)
def create_construction_site(
    site_data: ConstructionSiteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_site = ConstructionSite(
        name=site_data.name,
        description=site_data.description,
        owner_id=current_user.id
    )
    db.add(new_site)
    db.commit()
    db.refresh(new_site)
    owner_member = SiteMember(
        site_id=new_site.id,
        user_id=current_user.id,
        role="OWNER"
    )
    db.add(owner_member)
    db.commit()
    return new_site
@router.get(
    "",
    response_model=list[ConstructionSiteResponse]
)
def get_construction_sites(
    search: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = (
        db.query(ConstructionSite)
        .outerjoin(
            SiteMember,
            ConstructionSite.id == SiteMember.site_id
        )
        .filter(
            (ConstructionSite.owner_id == current_user.id)
            | (SiteMember.user_id == current_user.id)
        )
    )

    if search:
        query = query.filter(
            ConstructionSite.name.ilike(f"%{search}%")
        )

    sites = query.distinct().all()

    return sites

@router.get(
    "/{site_id}",
    response_model=ConstructionSiteResponse
)
def get_construction_site(
    site_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy công trình"
        )

    is_owner = site.owner_id == current_user.id

    is_member = db.query(SiteMember).filter(
        SiteMember.site_id == site_id,
        SiteMember.user_id == current_user.id
    ).first()

    if not is_owner and not is_member:
        raise HTTPException(
            status_code=403,
            detail="Bạn không có quyền xem công trình này"
        )

    return site

@router.put(
    "/{site_id}",
    response_model=ConstructionSiteResponse
)
def update_construction_site(
    site_id: int,
    site_data: ConstructionSiteUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy công trình"
        )

    if site.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Chỉ OWNER mới có quyền cập nhật công trình"
        )

    if site_data.name is not None:
        site.name = site_data.name

    if site_data.description is not None:
        site.description = site_data.description

    db.commit()
    db.refresh(site)

    return site

@router.patch(
    "/{site_id}",
    response_model=ConstructionSiteResponse
)
def patch_construction_site(
    site_id: int,
    site_data: ConstructionSiteUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy công trình"
        )

    if site.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Chỉ OWNER mới có quyền cập nhật công trình"
        )

    if site_data.name is not None:
        site.name = site_data.name

    if site_data.description is not None:
        site.description = site_data.description

    db.commit()
    db.refresh(site)

    return site

@router.delete(
    "/{site_id}"
)
def delete_construction_site(
    site_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy công trình"
        )

    if site.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Chỉ OWNER mới có quyền xóa công trình"
        )

  
    db.query(SiteMember).filter(
        SiteMember.site_id == site_id
    ).delete()

   
    db.delete(site)

    db.commit()

    return {
        "message": "Xóa công trình thành công"
    }
@router.post(
    "/{site_id}/members",
    response_model=SiteMemberResponse
)
def add_member(
    site_id: int,
    member_data: SiteMemberCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy công trình"
        )

    if site.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Chỉ OWNER mới có quyền thêm thành viên"
        )

    user = db.query(User).filter(
        User.id == member_data.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy user"
        )

    existing_member = db.query(SiteMember).filter(
        SiteMember.site_id == site_id,
        SiteMember.user_id == member_data.user_id
    ).first()

    if existing_member:
        raise HTTPException(
            status_code=400,
            detail="User đã là thành viên của công trình"
        )

    new_member = SiteMember(
        site_id=site_id,
        user_id=member_data.user_id,
        role=member_data.role
    )

    db.add(new_member)
    db.commit()
    db.refresh(new_member)

    return new_member
@router.delete(
    "/{site_id}/members/{user_id}"
)
def remove_member(
    site_id: int,
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy công trình"
        )

    if site.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Chỉ OWNER mới có quyền xóa thành viên"
        )

    member = db.query(SiteMember).filter(
        SiteMember.site_id == site_id,
        SiteMember.user_id == user_id
    ).first()

    if not member:
        raise HTTPException(
            status_code=404,
            detail="User không phải là thành viên của công trình"
        )

    if member.role == "OWNER":
        raise HTTPException(
            status_code=400,
            detail="Không thể xóa OWNER của công trình"
        )

    db.delete(member)
    db.commit()

    return {
        "message": "Xóa thành viên thành công"
    }
    
@router.get(
    "/{site_id}/members",
    response_model=list[SiteMemberResponse]
)
def get_site_members(
    site_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy công trình"
        )

    is_owner = site.owner_id == current_user.id

    is_member = db.query(SiteMember).filter(
        SiteMember.site_id == site_id,
        SiteMember.user_id == current_user.id
    ).first()

    if not is_owner and not is_member:
        raise HTTPException(
            status_code=403,
            detail="Bạn không có quyền xem danh sách thành viên"
        )

    members = db.query(SiteMember).filter(
        SiteMember.site_id == site_id
    ).all()

    return members