# T3.2 Report: UserDepartment + DepartmentAdmin Models

## Summary

Implemented `UserDepartment` and `DepartmentAdmin` models in `backend/apps/org/models.py` and updated admin registration.

## Changes

### models.py
- **UserDepartment**: Links `UserProfile` to `Department` with `is_primary` flag and `status` choices (`active`/`leave`/`suspended`). Table: `sys_user_department`.
- **DepartmentAdmin**: Links `UserProfile` to `Department` as an admin. Table: `sys_department_admin`.
- Both have `unique_together` constraints on `(user, department)`.

### admin.py
- Renamed existing `DepartmentAdmin` admin class to `DepartmentModelAdmin` to avoid conflict with the new `DepartmentAdmin` model.
- Registered `UserDepartment` (as `UserDepartmentAdmin`) and `DepartmentAdmin` (as `DepartmentAdminModelAdmin`).

### Migration
- Created `apps/org/migrations/0002_userdepartment_departmentadmin.py`.

## Files Modified
- `backend/apps/org/models.py`
- `backend/apps/org/admin.py`
- `backend/apps/org/migrations/0002_userdepartment_departmentadmin.py` (generated)
