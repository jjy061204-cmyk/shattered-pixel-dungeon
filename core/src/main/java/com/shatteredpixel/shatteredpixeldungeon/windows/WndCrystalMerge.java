/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 시공의 결정 한꺼번에 합치기: 막대로 몇 번 합칠지 고르고, 위 별까지 이어서 합칠 수도 있음
 *  (12-22 밤: 결정은 소환서 속에 보관 — 소환서 창의 결정 칸을 눌러 엶)
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.AmountPicker;
import com.shatteredpixel.shatteredpixeldungeon.ui.CheckBox;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.SummonPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;

public class WndCrystalMerge extends Window {

	private final int stars, need;
	private RenderedTextBlock sum;
	private AmountPicker pick;
	private CheckBox cascade;
	private RedButton go, cancel;
	private final int W;

	//back이 있으면 (소환서 창에서 열었을 때) 끝나고 그 창을 다시 엶
	public WndCrystalMerge( final int stars, final TamingCapsule back ){
		super( 0, 0, SummonPane.windowChrome() );
		this.stars = stars;
		need = TimeCrystal.mergeCost( stars );
		int have = TimeCrystal.count( Dungeon.hero, stars );
		int max = Math.max( 1, have / need );
		W = PixelScene.landscape() ? 150 : 120;

		TimeCrystal c = new TimeCrystal( stars );
		IconTitle title = new IconTitle( new ItemSprite( c ), Messages.titleCase( c.name() ) + " x" + have );
		title.setRect( 0, 0, W, 0 );
		add( title );

		RenderedTextBlock info = PixelScene.renderTextBlock( Messages.get( WndCrystalMerge.class, "info", need, stars, stars + 1 ), 6 );
		info.maxWidth( W );
		info.hardlight( 0xB8C4F0 );
		info.setPos( 0, title.bottom() + 3 );
		add( info );

		pick = new AmountPicker( 1, max, max ){
			@Override
			protected void onChange(){ refresh(); }
		};
		pick.setRect( 0, info.bottom() + 5, W, AmountPicker.HEIGHT );
		add( pick );

		cascade = new CheckBox( Messages.get( WndCrystalMerge.class, "cascade" ) ){
			@Override
			protected void onClick(){ super.onClick(); refresh(); }
		};
		cascade.checked( stars + 1 < TimeCrystal.MAX_STARS );
		cascade.enable( stars + 1 < TimeCrystal.MAX_STARS );
		cascade.setRect( 0, pick.bottom() + 2, W, 16 );
		add( cascade );

		sum = PixelScene.renderTextBlock( "", 6 );
		sum.maxWidth( W );
		sum.hardlight( 0xFFE8A0 );
		sum.setPos( 0, cascade.bottom() + 4 );
		add( sum );

		go = new RedButton( Messages.get( WndCrystalMerge.class, "go" ) ){
			@Override
			protected void onClick(){
				hide();
				TimeCrystal.merge( Dungeon.hero, stars, pick.value(), cascade.checked() );
				if (back != null) GameScene.show( new WndSummonBook( back ) );
			}
		};
		go.textColor( TITLE_COLOR );
		add( go );
		cancel = new RedButton( Messages.get( WndCrystalMerge.class, "cancel" ) ){
			@Override
			protected void onClick(){
				hide();
				if (back != null) GameScene.show( new WndSummonBook( back ) );
			}
		};
		add( cancel );
		refresh();
	}

	private void refresh(){
		if (go == null) return;
		StringBuilder b = new StringBuilder();
		int n = pick.value();
		for (int s = stars; s < TimeCrystal.MAX_STARS; s++){
			if (s > stars){
				n = (n + TimeCrystal.count( Dungeon.hero, s )) / TimeCrystal.mergeCost( s );
				if (n <= 0) break;
				b.append( "\n" );
			}
			b.append( Messages.get( WndCrystalMerge.class, "result", n * TimeCrystal.mergeCost( s ), s, n, s + 1 ) );
			if (!cascade.checked()) break;
		}
		sum.text( b.toString() );
		float y = sum.bottom() + 4;
		go.setRect( 0, y, W * 0.62f, 18 );
		cancel.setRect( go.right() + 2, y, W - go.right() - 2, 18 );
		resize( W, (int) cancel.bottom() );
	}
}
