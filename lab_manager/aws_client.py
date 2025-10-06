"""AWS EC2 client wrapper for lab management."""

import boto3
from botocore.exceptions import ClientError, ProfileNotFound, NoCredentialsError


class AWSClient:
    """Wrapper for AWS EC2 client with profile support."""
    
    def __init__(self, profile_name='default', region_name=None):
        """
        Initialize AWS EC2 client.
        
        Args:
            profile_name: AWS profile name from ~/.aws/credentials (default: 'default')
            region_name: AWS region name (optional, overrides profile's default region)
        
        Raises:
            ProfileNotFound: If the specified profile doesn't exist
            NoCredentialsError: If no credentials are found
        """
        self.profile_name = profile_name
        self.region_name = region_name
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region_name)
            self.ec2 = session.client('ec2')
            self.ec2_resource = session.resource('ec2')
        except ProfileNotFound:
            raise ProfileNotFound(
                f"AWS profile '{profile_name}' not found in ~/.aws/credentials"
            )
        except NoCredentialsError:
            raise NoCredentialsError(
                "No AWS credentials found. Please configure ~/.aws/credentials"
            )
    
    def get_instances_by_lab(self, lab_name):
        """
        Get all EC2 instances tagged with specified lab name.
        
        Args:
            lab_name: Value of the 'Lab' tag to filter by
        
        Returns:
            List of EC2 instance objects
        """
        try:
            filters = [
                {
                    'Name': 'tag:Lab',
                    'Values': [lab_name]
                }
            ]
            instances = list(self.ec2_resource.instances.filter(Filters=filters))
            return instances
        except ClientError as e:
            raise Exception(f"Error fetching instances: {e}")
    
    def get_all_lab_instances(self):
        """
        Get all EC2 instances that have a 'Lab' tag.
        
        Returns:
            List of EC2 instance objects
        """
        try:
            filters = [
                {
                    'Name': 'tag-key',
                    'Values': ['Lab']
                }
            ]
            instances = list(self.ec2_resource.instances.filter(Filters=filters))
            return instances
        except ClientError as e:
            raise Exception(f"Error fetching instances: {e}")
    
    def start_instances(self, instance_ids):
        """
        Start specified EC2 instances.
        
        Args:
            instance_ids: List of instance IDs to start
        
        Returns:
            Response from EC2 API
        """
        try:
            response = self.ec2.start_instances(InstanceIds=instance_ids)
            return response
        except ClientError as e:
            raise Exception(f"Error starting instances: {e}")
    
    def stop_instances(self, instance_ids):
        """
        Stop specified EC2 instances.
        
        Args:
            instance_ids: List of instance IDs to stop
        
        Returns:
            Response from EC2 API
        """
        try:
            response = self.ec2.stop_instances(InstanceIds=instance_ids)
            return response
        except ClientError as e:
            raise Exception(f"Error stopping instances: {e}")
