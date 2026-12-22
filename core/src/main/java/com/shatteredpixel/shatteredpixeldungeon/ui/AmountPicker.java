/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 개수 고르기 (12-22 밤): 끌어서 고르는 막대 + -10 · -1 · +1 · +10 단추. 수가 수백이어도 되도록 눈금 없이
 *  소환 주문서 여러 장 읽기(WndSummonCount)와 시공의 결정 합치기(WndCrystalMerge)가 씀
 */

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.ui.Component;

public abstract class AmountPicker extends Component {

	public static final int HEIGHT = 33;

	private final int min, max;
	private int value;
	private RenderedTextBlock num;
	private ColorBlock track, fill, knob, knobIn;
	private PointerArea area;
	private RedButton[] btns;
	private static final int[] STEP = { -10, -1, 1, 10 };

	public AmountPicker( int min, int max, int value ){
		super();
		this.min = min;
		this.max = Math.max( min, max );
		this.value = Math.max( min, Math.min( this.max, value ) );
		btns = new RedButton[STEP.length];
		for (int i = 0; i < STEP.length; i++){
			final int d = STEP[i];
			btns[i] = new RedButton( (d > 0 ? "+" : "") + d, 7 ){
				@Override
				protected void onClick(){ set( AmountPicker.this.value + d ); }
			};
			add( btns[i] );
		}
		num = PixelScene.renderTextBlock( 9 );
		num.hardlight( Window.TITLE_COLOR );
		add( num );
		track = new ColorBlock( 1, 1, 0xFF0C0A1C ); add( track );
		fill = new ColorBlock( 1, 1, 0xFF6A66C8 ); add( fill );
		knob = new ColorBlock( 5, 11, 0xFF12102C ); add( knob );
		knobIn = new ColorBlock( 3, 9, 0xFFC8D4FF ); add( knobIn );
		area = new PointerArea( 0, 0, 0, 0 ){
			private boolean down = false;
			@Override
			protected void onPointerDown( PointerEvent event ){ down = true; drag( event ); }
			@Override
			protected void onPointerUp( PointerEvent event ){ down = false; }
			@Override
			protected void onDrag( PointerEvent event ){ if (down) drag( event ); }
			private void drag( PointerEvent event ){
				float px = camera().screenToCamera( (int) event.current.x, (int) event.current.y ).x;
				float t = Math.max( 0, Math.min( 1, (px - track.x) / Math.max( 1f, track.width() ) ) );
				set( AmountPicker.this.min + Math.round( t * (AmountPicker.this.max - AmountPicker.this.min) ) );
			}
		};
		add( area );
	}

	protected abstract void onChange();

	public int value(){ return value; }

	private void set( int v ){
		v = Math.max( min, Math.min( max, v ) );
		if (v == value) return;
		value = v;
		place();
		onChange();
	}

	@Override
	protected void layout(){
		if (btns == null) return;
		float bw = 19;
		btns[0].setRect( x, y, bw, 15 );
		btns[1].setRect( x + bw + 1, y, bw, 15 );
		btns[3].setRect( x + width - bw, y, bw, 15 );
		btns[2].setRect( x + width - 2 * bw - 1, y, bw, 15 );
		track.x = x + 3; track.y = y + 24; track.size( width - 6, 3 );
		area.x = x; area.y = y + 17; area.width = width; area.height = 16;
		height = HEIGHT;
		place();
	}

	private void place(){
		num.text( value + " / " + max );
		num.setPos( x + (width - num.width()) / 2f, y + (15 - num.height()) / 2f );
		PixelScene.align( num );
		float t = max == min ? 1f : (value - min) / (float) (max - min);
		fill.x = track.x; fill.y = track.y; fill.size( Math.max( 1, track.width() * t ), 3 );
		knob.x = track.x + track.width() * t - 2.5f; knob.y = track.y - 4;
		PixelScene.align( knob );
		knobIn.x = knob.x + 1; knobIn.y = knob.y + 1;
		btns[0].enable( value > min ); btns[1].enable( value > min );
		btns[2].enable( value < max ); btns[3].enable( value < max );
	}
}
