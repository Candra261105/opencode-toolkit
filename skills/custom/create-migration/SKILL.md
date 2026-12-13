---
name: create-migration
description: Use when the user explicitly asks to create a database migration, add or change a column, or prepare a reversible schema change in an existing project.
---

# Create one project-native migration

Create the requested migration files; do not apply them to a database.

1. Read the project's database configuration, recent migrations and documented
   validation commands. Follow its existing framework, SQL dialect, naming and
   numbering. Use a timestamp only if that is the project's convention.
2. Confirm the target table, data type, nullability and existing-data impact.
   Ask about anything that changes the schema's meaning. Do not infer permission
   to drop data, rewrite deployed migrations or access production.
3. Create only the requested change. Follow the project's rollback convention:
   paired files, an up/down API, or a documented reverse migration. If reversal
   would lose data or is unsupported, state that limit instead of inventing a
   safe rollback.
4. Run the project's existing migration or schema checks when they are local
   and non-destructive. Do not assume Prisma, install a validator, invoke a
   missing skill script or silently connect to a database. If no safe check is
   available, report that validation is blocked and what is needed.
5. Report the files created, the actual checks and their results, the rollback
   approach and any remaining risks.

Applying a migration, resetting a database, dropping data, installing
dependencies or changing credentials requires separate explicit permission.
