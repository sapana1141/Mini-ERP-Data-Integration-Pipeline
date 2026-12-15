from sqlalchemy import Column, DateTime, Integer, String, func

from app.core.tenant_db import TenantBase


class WarrantyClaim(TenantBase):
    __tablename__ = "warranty_claims"

    id = Column(Integer, primary_key=True)

    # Business key (unique) + required field
    customer_name = Column(String, nullable=False)
    compressor_sr_no = Column(String, nullable=False, unique=True)

    # Other fields (kept as strings to match the existing UI/import format)
    date = Column(String)
    dealer_name = Column(String)
    exp_domastic = Column(String)  # NOTE: spelling kept for backward compatibility
    model = Column(String)
    frr_no = Column(String)
    frr_dt = Column(String)
    fsr_no = Column(String)
    fsr_dt = Column(String)
    nature_of_complaint = Column(String)
    disp_date = Column(String)
    comm_date = Column(String)
    runhrs = Column(String)
    rpm = Column(String)
    application_market_segment = Column(String)
    period_dd_to_dc_in_months = Column(String)
    fsr_site_observations = Column(String)
    cyl_number_details_if_any = Column(String)
    open_close = Column(String)
    spares_part_replaced = Column(String)
    row_hash_id = Column(String)

    # Audit columns: used for incremental sync and auditing
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
