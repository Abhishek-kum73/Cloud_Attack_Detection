import logging
import boto3
from app.config import settings

logger = logging.getLogger(__name__)

def block_ip(ip_address: str) -> bool:
    """
    Blocks an IP address by adding a DENY rule to the configured AWS Network ACL.
    Since NACL rule numbers must be unique, this function attempts to find an 
    available rule number between 100 and 32000.
    """
    if not settings.AWS_NACL_ID:
        logger.warning(f"AWS_NACL_ID not configured. Mocking block for IP: {ip_address}")
        return True

    try:
        # Initialize boto3 client
        client = boto3.client(
            'ec2',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )

        # 1. Get the current rules for the NACL to find an available rule number
        response = client.describe_network_acls(
            NetworkAclIds=[settings.AWS_NACL_ID]
        )
        
        nacl = response['NetworkAcls'][0]
        existing_rules = nacl['Entries']
        
        # Extract existing rule numbers
        rule_numbers = {rule['RuleNumber'] for rule in existing_rules}
        
        # Check if IP is already blocked
        for rule in existing_rules:
            if rule.get('CidrBlock') == f"{ip_address}/32" and rule.get('RuleAction') == 'deny':
                logger.info(f"IP {ip_address} is already blocked in NACL.")
                return True

        # Find an available rule number starting from 100
        new_rule_number = None
        for i in range(100, 32000):
            if i not in rule_numbers:
                new_rule_number = i
                break
                
        if not new_rule_number:
            logger.error("No available NACL rule numbers.")
            return False

        # 2. Add the DENY rule
        client.create_network_acl_entry(
            NetworkAclId=settings.AWS_NACL_ID,
            RuleNumber=new_rule_number,
            Protocol='-1', # All protocols
            RuleAction='deny',
            Egress=False, # Ingress rule
            CidrBlock=f"{ip_address}/32"
        )
        
        logger.info(f"Successfully blocked {ip_address} using NACL {settings.AWS_NACL_ID} (Rule #{new_rule_number}).")
        return True

    except Exception as e:
        logger.error(f"Failed to block IP {ip_address} via AWS: {e}")
        return False
