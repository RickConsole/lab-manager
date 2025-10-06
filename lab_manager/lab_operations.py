"""Lab management operations."""

from collections import defaultdict
from tabulate import tabulate
from colorama import Fore, Style, init

# Initialize colorama for cross-platform colored output
init(autoreset=True)


class LabManager:
    """High-level lab management operations."""
    
    def __init__(self, aws_client):
        """
        Initialize LabManager.
        
        Args:
            aws_client: AWSClient instance
        """
        self.client = aws_client
    
    def list_labs(self):
        """
        List all available labs with instance counts and states.
        
        Returns:
            Dictionary mapping lab names to instance information
        """
        instances = self.client.get_all_lab_instances()
        
        if not instances:
            return {}
        
        # Group instances by lab name
        labs = defaultdict(lambda: {'instances': [], 'running': 0, 'stopped': 0, 'other': 0})
        
        for instance in instances:
            lab_name = self._get_tag_value(instance, 'Lab')
            if lab_name:
                labs[lab_name]['instances'].append(instance)
                state = instance.state['Name']
                if state == 'running':
                    labs[lab_name]['running'] += 1
                elif state == 'stopped':
                    labs[lab_name]['stopped'] += 1
                else:
                    labs[lab_name]['other'] += 1
        
        return dict(labs)
    
    def get_lab_status(self, lab_name):
        """
        Get detailed status of a specific lab.
        
        Args:
            lab_name: Name of the lab to check
        
        Returns:
            List of dictionaries containing instance details
        """
        instances = self.client.get_instances_by_lab(lab_name)
        
        if not instances:
            return []
        
        status_list = []
        for instance in instances:
            status_list.append({
                'instance_id': instance.id,
                'name': self._get_tag_value(instance, 'Name') or 'N/A',
                'type': instance.instance_type,
                'state': instance.state['Name'],
                'public_ip': instance.public_ip_address or 'N/A',
                'private_ip': instance.private_ip_address or 'N/A',
                'launch_time': instance.launch_time.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return status_list
    
    def start_lab(self, lab_name):
        """
        Start all instances in a lab.
        
        Args:
            lab_name: Name of the lab to start
        
        Returns:
            Dictionary with success status and message
        """
        instances = self.client.get_instances_by_lab(lab_name)
        
        if not instances:
            return {
                'success': False,
                'message': f"No instances found for lab '{lab_name}'"
            }
        
        # Filter instances that are not already running
        startable_instances = [
            inst for inst in instances 
            if inst.state['Name'] in ['stopped', 'stopping']
        ]
        
        if not startable_instances:
            return {
                'success': True,
                'message': f"All instances in lab '{lab_name}' are already running or in transition"
            }
        
        instance_ids = [inst.id for inst in startable_instances]
        
        try:
            self.client.start_instances(instance_ids)
            return {
                'success': True,
                'message': f"Started {len(instance_ids)} instance(s) in lab '{lab_name}'",
                'instance_ids': instance_ids
            }
        except Exception as e:
            return {
                'success': False,
                'message': f"Error starting instances: {str(e)}"
            }
    
    def stop_lab(self, lab_name):
        """
        Stop all instances in a lab.
        
        Args:
            lab_name: Name of the lab to stop
        
        Returns:
            Dictionary with success status and message
        """
        instances = self.client.get_instances_by_lab(lab_name)
        
        if not instances:
            return {
                'success': False,
                'message': f"No instances found for lab '{lab_name}'"
            }
        
        # Filter instances that are not already stopped
        stoppable_instances = [
            inst for inst in instances 
            if inst.state['Name'] in ['running', 'pending']
        ]
        
        if not stoppable_instances:
            return {
                'success': True,
                'message': f"All instances in lab '{lab_name}' are already stopped or stopping"
            }
        
        instance_ids = [inst.id for inst in stoppable_instances]
        
        try:
            self.client.stop_instances(instance_ids)
            return {
                'success': True,
                'message': f"Stopped {len(instance_ids)} instance(s) in lab '{lab_name}'",
                'instance_ids': instance_ids
            }
        except Exception as e:
            return {
                'success': False,
                'message': f"Error stopping instances: {str(e)}"
            }
    
    @staticmethod
    def _get_tag_value(instance, tag_key):
        """
        Get the value of a specific tag from an instance.
        
        Args:
            instance: EC2 instance object
            tag_key: Name of the tag to retrieve
        
        Returns:
            Tag value or None if not found
        """
        if instance.tags:
            for tag in instance.tags:
                if tag['Key'] == tag_key:
                    return tag['Value']
        return None
    
    @staticmethod
    def format_lab_list(labs):
        """
        Format lab list for display.
        
        Args:
            labs: Dictionary of lab information
        
        Returns:
            Formatted string for display
        """
        if not labs:
            return "No labs found with 'Lab' tag."
        
        table_data = []
        for lab_name, info in sorted(labs.items()):
            total = len(info['instances'])
            running = info['running']
            stopped = info['stopped']
            other = info['other']
            
            # Color-code the status
            status_parts = []
            if running > 0:
                status_parts.append(f"{Fore.GREEN}{running} running{Style.RESET_ALL}")
            if stopped > 0:
                status_parts.append(f"{Fore.RED}{stopped} stopped{Style.RESET_ALL}")
            if other > 0:
                status_parts.append(f"{Fore.YELLOW}{other} other{Style.RESET_ALL}")
            
            status = ", ".join(status_parts)
            
            table_data.append([lab_name, total, status])
        
        headers = ["Lab Name", "Total Instances", "Status"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    
    @staticmethod
    def format_status(status_list):
        """
        Format instance status for display.
        
        Args:
            status_list: List of instance status dictionaries
        
        Returns:
            Formatted string for display
        """
        if not status_list:
            return "No instances found for this lab."
        
        table_data = []
        for status in status_list:
            # Color-code the state
            state = status['state']
            if state == 'running':
                state_colored = f"{Fore.GREEN}{state}{Style.RESET_ALL}"
            elif state == 'stopped':
                state_colored = f"{Fore.RED}{state}{Style.RESET_ALL}"
            else:
                state_colored = f"{Fore.YELLOW}{state}{Style.RESET_ALL}"
            
            table_data.append([
                status['instance_id'],
                status['name'],
                status['type'],
                state_colored,
                status['public_ip'],
                status['private_ip']
            ])
        
        headers = ["Instance ID", "Name", "Type", "State", "Public IP", "Private IP"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
