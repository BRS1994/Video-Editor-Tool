"""
Video effects and filters
"""

from typing import Dict, Any, List


class Effects:
    """Video effects and filters"""
    
    @staticmethod
    def get_available_effects() -> List[str]:
        """
        Get list of available effects
        
        Returns:
            List[str]: List of effect names
        """
        return [
            'brightness',
            'contrast',
            'saturation',
            'hue',
            'blur',
            'sharpen',
            'noise',
            'vintage',
            'black_and_white',
            'sepia'
        ]
    
    @staticmethod
    def get_effect_parameters(effect_name: str) -> Dict[str, Any]:
        """
        Get parameters for a specific effect
        
        Args:
            effect_name: Name of the effect
            
        Returns:
            Dict[str, Any]: Effect parameters
        """
        parameters = {
            'brightness': {
                'value': {'type': 'float', 'min': -1.0, 'max': 1.0, 'default': 0.0}
            },
            'contrast': {
                'value': {'type': 'float', 'min': 0.0, 'max': 3.0, 'default': 1.0}
            },
            'saturation': {
                'value': {'type': 'float', 'min': 0.0, 'max': 3.0, 'default': 1.0}
            },
            'hue': {
                'value': {'type': 'float', 'min': -180.0, 'max': 180.0, 'default': 0.0}
            },
            'blur': {
                'radius': {'type': 'int', 'min': 1, 'max': 20, 'default': 5}
            },
            'sharpen': {
                'strength': {'type': 'float', 'min': 0.0, 'max': 2.0, 'default': 1.0}
            },
            'noise': {
                'amount': {'type': 'float', 'min': 0.0, 'max': 1.0, 'default': 0.1}
            },
            'vintage': {
                'intensity': {'type': 'float', 'min': 0.0, 'max': 1.0, 'default': 0.5}
            },
            'black_and_white': {},
            'sepia': {
                'intensity': {'type': 'float', 'min': 0.0, 'max': 1.0, 'default': 0.8}
            }
        }
        
        return parameters.get(effect_name, {})
    
    @staticmethod
    def get_ffmpeg_filter(effect_name: str, parameters: Dict[str, Any]) -> str:
        """
        Get FFmpeg filter string for an effect
        
        Args:
            effect_name: Name of the effect
            parameters: Effect parameters
            
        Returns:
            str: FFmpeg filter string
        """
        if effect_name == 'brightness':
            value = parameters.get('value', 0.0)
            return f'eq=brightness={value}'
        
        elif effect_name == 'contrast':
            value = parameters.get('value', 1.0)
            return f'eq=contrast={value}'
        
        elif effect_name == 'saturation':
            value = parameters.get('value', 1.0)
            return f'eq=saturation={value}'
        
        elif effect_name == 'hue':
            value = parameters.get('value', 0.0)
            return f'hue=h={value}'
        
        elif effect_name == 'blur':
            radius = parameters.get('radius', 5)
            return f'boxblur={radius}:{radius}'
        
        elif effect_name == 'sharpen':
            strength = parameters.get('strength', 1.0)
            return f'unsharp=5:5:{strength}:5:5:0'
        
        elif effect_name == 'noise':
            amount = parameters.get('amount', 0.1)
            return f'noise=alls={amount}'
        
        elif effect_name == 'vintage':
            intensity = parameters.get('intensity', 0.5)
            return f'colorbalance=rs={intensity}:gs={intensity}:bs={intensity}'
        
        elif effect_name == 'black_and_white':
            return 'hue=s=0'
        
        elif effect_name == 'sepia':
            intensity = parameters.get('intensity', 0.8)
            return f'colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131'
        
        else:
            return ''
    
    @staticmethod
    def get_transitions() -> List[str]:
        """
        Get list of available transitions
        
        Returns:
            List[str]: List of transition names
        """
        return [
            'fade_in',
            'fade_out',
            'cross_fade',
            'slide_left',
            'slide_right',
            'slide_up',
            'slide_down',
            'zoom_in',
            'zoom_out',
            'dissolve'
        ]
    
    @staticmethod
    def get_transition_parameters(transition_name: str) -> Dict[str, Any]:
        """
        Get parameters for a specific transition
        
        Args:
            transition_name: Name of the transition
            
        Returns:
            Dict[str, Any]: Transition parameters
        """
        parameters = {
            'fade_in': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 5.0, 'default': 1.0}
            },
            'fade_out': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 5.0, 'default': 1.0}
            },
            'cross_fade': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 3.0, 'default': 1.0}
            },
            'slide_left': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 3.0, 'default': 1.0}
            },
            'slide_right': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 3.0, 'default': 1.0}
            },
            'slide_up': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 3.0, 'default': 1.0}
            },
            'slide_down': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 3.0, 'default': 1.0}
            },
            'zoom_in': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 3.0, 'default': 1.0},
                'scale': {'type': 'float', 'min': 1.1, 'max': 3.0, 'default': 1.5}
            },
            'zoom_out': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 3.0, 'default': 1.0},
                'scale': {'type': 'float', 'min': 0.3, 'max': 0.9, 'default': 0.5}
            },
            'dissolve': {
                'duration': {'type': 'float', 'min': 0.1, 'max': 3.0, 'default': 1.0}
            }
        }
        
        return parameters.get(transition_name, {})
