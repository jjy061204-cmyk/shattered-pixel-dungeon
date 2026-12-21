/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 시공의 결정 한꺼번에 합치기 (12-22 아침): 막대로 몇 번 합칠지 고르고, 위 별까지 이어서 합칠 수도 있음
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.CheckBox;
import com.shatteredpixel.shatteredpixeldungeon.ui.OptionSlider;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.SummonPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;

public class WndCrystalMerge extends Window {

	private final TimeCrystal c;
	private final int need, max;
	private RenderedTextBlock sum;
	private OptionSlider slider;
	private CheckBox cascade;
	private float W;

	public WndCrystalMerge( final TimeCrystal crystal ){
		super( 0, 0, SummonPane.windowChrome() );
		c = crystal;
		need = TimeCrystal.mergeCost( c.stars );
		max = Math.max( 1, c.quantity() / need );
		W = PixelScene.landscape() ? 150 : 124;

		IconTitle title = new IconTitle( new ItemSprite( c ), Messages.titleCase( c.name() ) + " x" + c.quantity() );
		title.setRect( 0, 0, W, 0 );
		add( title );

		RenderedTextBlock info = PixelScene.renderTextBlock( Messages.get( WndCrystalMerge.class, "info", need, c.stars, c.stars + 1 ), 6 );
		info.maxWidth( (int) W );
		info.setPos( 0, title.bottom() + 3 );
		add( info );
		float y = info.bottom() + 3;

		slider = new OptionSlider( Messages.get( WndCrystalMerge.class, "times" ), "1", Integer.toString( max ), 1, max ){
			@Override
			protected void onChange(){ refresh(); }
		};
		slider.setSelectedValue( max );
		slider.setRect( 0, y, W, 24 );
		add( slider );
		y = slider.bottom() + 2;

		cascade = new CheckBox( Messages.get( WndCrystalMerge.class, "cascade" ) ){
			@Override
			protected void onClick(){ super.onClick(); refresh(); }
		};
		cascade.checked( c.stars + 1 < TimeCrystal.MAX_STARS );
		cascade.enable( c.stars + 1 < TimeCrystal.MAX_STARS );
		cascade.setRect( 0, y, W, 16 );
		add( cascade );
		y = cascade.bottom() + 3;

		sum = PixelScene.renderTextBlock( "", 6 );
		sum.maxWidth( (int) W );
		sum.hardlight( 0xC8D0FF );
		sum.setPos( 0, y );
		add( sum );

		refresh();
	}

	private void refresh(){
		int t = slider.getSelectedValue();
		//이어서 합치면 맨 위 결과를 미리 셈
		StringBuilder b = new StringBuilder( Messages.get( WndCrystalMerge.class, "result", t * need, c.stars, t, c.stars + 1 ) );
		if (cascade.checked()){
			int carry = t;
			for (int s = c.stars + 1; s < TimeCrystal.MAX_STARS; s++){
				TimeCrystal have = TimeCrystal.find( Dungeon.hero, s );
				int pool = carry + (have == null ? 0 : have.quantity());
				int n = pool / TimeCrystal.mergeCost( s );
				if (n <= 0) break;
				b.append( "\n" ).append( Messages.get( WndCrystalMerge.class, "result", n * TimeCrystal.mergeCost( s ), s, n, s + 1 ) );
				carry = n;
			}
		}
		sum.text( b.toString() );
		layoutButtons();
	}

	private RedButton go, cancel;

	private void layoutButtons(){
		if (go == null){
			go = new RedButton( Messages.get( WndCrystalMerge.class, "go" ) ){
				@Override
				protected void onClick(){
					hide();
					c.merge( Dungeon.hero, slider.getSelectedValue(), cascade.checked() );
				}
			};
			go.textColor( 0xC8D0FF );
			add( go );
			cancel = new RedButton( Messages.get( WndCrystalMerge.class, "cancel" ) ){
				@Override
				protected void onClick(){ hide(); }
			};
			add( cancel );
		}
		float y = sum.bottom() + 4;
		go.setRect( 0, y, (W - 2) / 2f, 18 );
		cancel.setRect( go.right() + 2, y, (W - 2) / 2f, 18 );
		resize( (int) W, (int) cancel.bottom() );
	}
}
