import Card from '@mui/material/Card';
import CardActions from '@mui/material/CardActions';
import CardContent from '@mui/material/CardContent';
import Button from '@mui/material/Button';



interface CardViewProps {
  title: string;
  text: string;
  hasAction?: boolean;
  actionText?: string;
}



export default function CardView({ title, text, hasAction, actionText }: CardViewProps) {
  return (
      <Card sx={{ minWidth: 275, minHeight:100 }}>
          <CardContent sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minHeight: 100 }}>
              <label style={{ fontSize: '3rem', display: 'block', textAlign: 'center', fontWeight: 'bold', width: '100%'}}>{text}</label>
              <label style={{ display: 'block', textAlign: 'center', width: '100%' }}>{title}</label>
          </CardContent>
          {hasAction ? (
              <CardActions>
                  <Button size="small">{actionText}</Button>
              </CardActions>
          ) : (
              <p></p>
          )}
      </Card>
  );
}