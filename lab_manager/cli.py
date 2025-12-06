"""Command-line interface for AWS Lab Manager."""

import sys
import click
from colorama import Fore, Style
from botocore.exceptions import ProfileNotFound, NoCredentialsError

from .aws_client import AWSClient
from .lab_operations import LabManager


@click.group()
@click.option('--profile', default='default', help='AWS profile name (default: default)')
@click.option('--region', default=None, help='AWS region (overrides profile default)')
@click.pass_context
def cli(ctx, profile, region):
    """AWS Lab Manager - Manage EC2 lab instances by tags."""
    ctx.ensure_object(dict)
    ctx.obj['profile'] = profile
    ctx.obj['region'] = region


@cli.command()
@click.option('--profile', default=None, help='AWS profile name (default: default)')
@click.option('--region', default=None, help='AWS region (overrides profile default)')
@click.pass_context
def list(ctx, profile, region):
    """List all available labs with their instance counts and states."""
    profile = profile or ctx.obj['profile']
    region = region or ctx.obj['region']
    
    try:
        client = AWSClient(profile_name=profile, region_name=region)
        manager = LabManager(client)
        
        region_info = f" region: {region}," if region else ""
        click.echo(f"\n{Fore.CYAN}Fetching labs from AWS (profile: {profile},{region_info})...{Style.RESET_ALL}\n")
        labs = manager.list_labs()
        
        output = manager.format_lab_list(labs)
        click.echo(output)
        
    except ProfileNotFound as e:
        click.echo(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)
    except NoCredentialsError as e:
        click.echo(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('lab_name')
@click.option('--profile', default=None, help='AWS profile name (default: default)')
@click.option('--region', default=None, help='AWS region (overrides profile default)')
@click.pass_context
def status(ctx, lab_name, profile, region):
    """Show detailed status of instances in a specific lab."""
    profile = profile or ctx.obj['profile']
    region = region or ctx.obj['region']
    
    try:
        client = AWSClient(profile_name=profile, region_name=region)
        manager = LabManager(client)
        
        region_info = f" region: {region}," if region else ""
        click.echo(f"\n{Fore.CYAN}Fetching status for lab '{lab_name}' (profile: {profile},{region_info})...{Style.RESET_ALL}\n")
        status_list = manager.get_lab_status(lab_name)
        
        if not status_list:
            click.echo(f"{Fore.YELLOW}No instances found for lab '{lab_name}'{Style.RESET_ALL}")
            return
        
        output = manager.format_status(status_list)
        click.echo(output)
        
    except ProfileNotFound as e:
        click.echo(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)
    except NoCredentialsError as e:
        click.echo(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('lab_name')
@click.option('--profile', default=None, help='AWS profile name (default: default)')
@click.option('--region', default=None, help='AWS region (overrides profile default)')
@click.pass_context
def start(ctx, lab_name, profile, region):
    """Start all instances in a specific lab."""
    profile = profile or ctx.obj['profile']
    region = region or ctx.obj['region']
    
    try:
        client = AWSClient(profile_name=profile, region_name=region)
        manager = LabManager(client)
        
        region_info = f" region: {region}," if region else ""
        click.echo(f"\n{Fore.CYAN}Starting lab '{lab_name}' (profile: {profile},{region_info})...{Style.RESET_ALL}\n")
        
        result = manager.start_lab(lab_name)
        
        if result['success']:
            click.echo(f"{Fore.GREEN}✓ {result['message']}{Style.RESET_ALL}")
            if 'instance_ids' in result:
                click.echo(f"\nInstance IDs: {', '.join(result['instance_ids'])}")
        else:
            click.echo(f"{Fore.YELLOW}{result['message']}{Style.RESET_ALL}")
        
    except ProfileNotFound as e:
        click.echo(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)
    except NoCredentialsError as e:
        click.echo(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('lab_name')
@click.option('--profile', default=None, help='AWS profile name (default: default)')
@click.option('--region', default=None, help='AWS region (overrides profile default)')
@click.option('--force', is_flag=True, help='Skip confirmation prompt')
@click.pass_context
def stop(ctx, lab_name, profile, region, force):
    """Stop all instances in a specific lab."""
    profile = profile or ctx.obj['profile']
    region = region or ctx.obj['region']
    
    try:
        client = AWSClient(profile_name=profile, region_name=region)
        manager = LabManager(client)
        
        # Get instances to confirm what will be stopped
        instances = client.get_instances_by_lab(lab_name)
        
        if not instances:
            click.echo(f"{Fore.YELLOW}No instances found for lab '{lab_name}'{Style.RESET_ALL}")
            return
        
        # Filter instances that will actually be stopped
        stoppable_instances = [
            inst for inst in instances 
            if inst.state['Name'] in ['running', 'pending']
        ]
        
        if not stoppable_instances:
            click.echo(f"{Fore.YELLOW}All instances in lab '{lab_name}' are already stopped or stopping{Style.RESET_ALL}")
            return
        
        # Show what will be stopped
        click.echo(f"\n{Fore.YELLOW}The following {len(stoppable_instances)} instance(s) will be stopped:{Style.RESET_ALL}")
        for inst in stoppable_instances:
            name = manager._get_tag_value(inst, 'Name') or 'N/A'
            click.echo(f"  - {inst.id} ({name}) - {inst.instance_type}")
        
        # Confirmation prompt (unless --force is used)
        if not force:
            click.echo()
            if not click.confirm(f"{Fore.RED}Are you sure you want to stop these instances?{Style.RESET_ALL}"):
                click.echo(f"{Fore.YELLOW}Operation cancelled{Style.RESET_ALL}")
                return
        
        region_info = f" region: {region}," if region else ""
        click.echo(f"\n{Fore.CYAN}Stopping lab '{lab_name}' (profile: {profile},{region_info})...{Style.RESET_ALL}\n")
        
        result = manager.stop_lab(lab_name)
        
        if result['success']:
            click.echo(f"{Fore.GREEN}✓ {result['message']}{Style.RESET_ALL}")
            if 'instance_ids' in result:
                click.echo(f"\nInstance IDs: {', '.join(result['instance_ids'])}")
        else:
            click.echo(f"{Fore.YELLOW}{result['message']}{Style.RESET_ALL}")
        
    except ProfileNotFound as e:
        click.echo(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)
    except NoCredentialsError as e:
        click.echo(f"{Fore.RED}Error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}", err=True)
        sys.exit(1)


def main():
    """Entry point for the CLI."""
    cli(obj={})


if __name__ == '__main__':
    main()
