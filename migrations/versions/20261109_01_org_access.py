
from alembic import op
import sqlalchemy as sa

revision = "20261109_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():

    # 1. Create organizations.

    op.create_table(
        "organizations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now()
        )
    )

    # 2. Create organization memberships.

    op.create_table(
        "organization_members",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("user.id"),
            nullable=False
        ),
        sa.Column(
            "organization_id",
            sa.Integer(),
            sa.ForeignKey("organizations.id"),
            nullable=False
        ),
        sa.Column("role", sa.String(30), nullable=False),
        sa.UniqueConstraint(
            "user_id",
            "organization_id",
            name="uq_user_organization"
        )
    )

    # 3. Add organization_id to existing patients.
    # Initially nullable so existing records can be assigned.

    op.add_column(
        "patients",
        sa.Column(
            "organization_id",
            sa.Integer(),
            nullable=True
        )
    )

    op.create_foreign_key(
        "fk_patients_organization",
        "patients",
        "organizations",
        ["organization_id"],
        ["id"]
    )

    # 4. Create a default organization for existing records.

    bind = op.get_bind()

    organization_id = bind.execute(
        sa.text("""
            INSERT INTO organizations (name)
            VALUES ('Default Organization')
            RETURNING id
        """)
    ).scalar_one()

    # 5. Assign all existing patients to the default organization.

    bind.execute(
        sa.text("""
            UPDATE patients
            SET organization_id = :organization_id
            WHERE organization_id IS NULL
        """),
        {"organization_id": organization_id}
    )

    # 6. Assign existing users to the default organization as admins.
    # This preserves access to existing development records.

    bind.execute(
        sa.text("""
            INSERT INTO organization_members
                (user_id, organization_id, role)
            SELECT id, :organization_id, 'admin'
            FROM "user"
        """),
        {"organization_id": organization_id}
    )

    # 7. Organization ID must now be required.

    op.alter_column(
        "patients",
        "organization_id",
        nullable=False
    )

    # 8. Remove the previous global unique constraint on patient_identifier.

    bind.execute(sa.text("""
        DO $$
        DECLARE
            constraint_name TEXT;
        BEGIN
            SELECT conname
            INTO constraint_name
            FROM pg_constraint
            WHERE conrelid = 'patients'::regclass
              AND contype = 'u'
              AND pg_get_constraintdef(oid) =
                  'UNIQUE (patient_identifier)'
            LIMIT 1;

            IF constraint_name IS NOT NULL THEN
                EXECUTE format(
                    'ALTER TABLE patients DROP CONSTRAINT %I',
                    constraint_name
                );
            END IF;
        END $$;
    """))

    # 9. Enforce uniqueness within each organization.

    op.create_unique_constraint(
        "uq_patient_organization_identifier",
        "patients",
        ["organization_id", "patient_identifier"]
    )

    # 10. Create patient access table.

    op.create_table(
        "patient_access",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("user.id"),
            nullable=False
        ),
        sa.Column(
            "patient_id",
            sa.Integer(),
            sa.ForeignKey("patients.id"),
            nullable=False
        ),
        sa.Column(
            "granted_by",
            sa.Integer(),
            sa.ForeignKey("user.id"),
            nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now()
        ),
        sa.UniqueConstraint(
            "user_id",
            "patient_id",
            name="uq_user_patient_access"
        )
    )


def downgrade():

    op.drop_table("patient_access")

    op.drop_constraint(
        "uq_patient_organization_identifier",
        "patients",
        type_="unique"
    )

    op.drop_constraint(
        "fk_patients_organization",
        "patients",
        type_="foreignkey"
    )

    op.drop_column("patients", "organization_id")

    # Restore the original global uniqueness constraint.

    op.create_unique_constraint(
        "patients_patient_identifier_key",
        "patients",
        ["patient_identifier"]
    )

    op.drop_table("organization_members")
    op.drop_table("organizations")
